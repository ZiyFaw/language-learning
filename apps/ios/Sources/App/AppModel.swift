import Foundation
import SwiftUI
import UserNotifications

@MainActor final class AppModel: ObservableObject {
    let authentication: Authentication
    let local: LocalStore
    let api: APIClient
    let audio=AudioCoordinator()
    @Published var preferences=Preferences()
    @Published var preferencePending=false
    @Published var plan=JSON.null
    @Published var catalog=[Lexeme]()
    @Published var progress=JSON.null
    @Published var message:String?
    @Published var busy=false
    @Published var ready=false
    @Published var activeCycle:JSON?
    @Published var onboarding=false
    private var connectedActive=true
    func deactivate() {
        connectedActive=false;audio.stopAll();api.stop();authentication.suspend()
        UNUserNotificationCenter.current().removePendingNotificationRequests(withIdentifiers:["study-reminder"])
    }
    init(local:LocalStore) {
        self.local=local; authentication=Authentication(); api=APIClient(authentication:authentication,store:local)
        preferences=(try? local.get(Preferences.self,for:"preferences")) ?? Preferences()
        preferencePending=(try? local.get(Bool.self,for:"preference-pending")) ?? false
        onboarding=(try? local.get(Bool.self,for:"onboarded")) != true
        activeCycle=try? local.get(JSON.self,for:"active-cycle")
        hydrateAccountCache()
    }
    func hydrateAccountCache() {
        plan=(try? local.get(JSON.self,for:"/v1/study-plans")) ?? .null
        progress=(try? local.get(JSON.self,for:"/v1/progress")) ?? .null
        if let cached=try? local.get(JSON.self,for:"/v1/catalog") {
            if case .array = cached { catalog=(try? cached.decode([Lexeme].self)) ?? [] }
            else { catalog=(try? cached["items"].decode([Lexeme].self)) ?? [] }
        } else { catalog=[] }
    }
    func refresh() async {
        guard connectedActive,authentication.signedIn else { ready=true; return }
        if local.account != authentication.account {
            local.useAccount(authentication.account)
            preferences=(try? local.get(Preferences.self,for:"preferences")) ?? Preferences()
            preferencePending=(try? local.get(Bool.self,for:"preference-pending")) ?? false
            activeCycle=try? local.get(JSON.self,for:"active-cycle")
            onboarding=(try? local.get(Bool.self,for:"onboarded")) != true
            hydrateAccountCache();api.refreshPending()
        }
        busy=true; defer { busy=false; ready=true }
        await api.flush()
        do {
            let preferenceJSON=try await api.request("/v1/preferences")
            let remote=try preferenceJSON.decode(Preferences.self)
            // A pending selection is not silently replaced or unioned with remote preferences.
            let pendingPreferences=try local.pending(includeBlocked:true).contains { $0.path=="/v1/preferences" }
            if !preferencePending || !pendingPreferences {
                preferences=remote; preferencePending=false
                try local.put(remote,for:"preferences"); try local.put(false,for:"preference-pending")
            }
            plan=try await api.cached("/v1/study-plans")
            if activeCycle == nil,let resumable=plan["cycles"].array.first { activeCycle=resumable;try local.put(resumable,for:"active-cycle") }
            let entries=try await api.cached("/v1/catalog")
            if case .array = entries { catalog=try entries.decode([Lexeme].self) } else { catalog=try entries["items"].decode([Lexeme].self) }
            progress=try await api.cached("/v1/progress")
            if let id=activeCycle?["id"].string { activeCycle=try await api.cached("/v1/cycles/\(id)"); try local.put(activeCycle,for:"active-cycle") }
            await scheduleReminder()
        } catch { message=error.localizedDescription }
    }
    func savePreferences(_ next:Preferences) async {
        var fields:[String:JSON]=["expected_revision":.number(Double(preferences.revision)),"enabled_modules":.array(next.enabledModules.map { .string($0.rawValue) }),"daily_minutes":.number(Double(next.dailyMinutes)),"timezone":.string(next.timezone),"question_language":.string(next.questionLanguage),"reminders":.bool(next.reminders),"ai_consent":.bool(next.aiConsent),"microphone_consent":.bool(next.microphoneConsent),"interests":.array(next.interests.map(JSON.string))]
        fields["goal_frequency"] = .number(Double(next.goalFrequency))
        fields["pinyin_enabled"] = .bool(next.pinyinEnabled)
        fields["audio_speed"] = .number(next.audioSpeed)
        fields["autoplay_audio"] = .bool(next.autoplayAudio)
        fields["quiet_start"] = .number(Double(next.quietStart))
        fields["quiet_end"] = .number(Double(next.quietEnd))
        fields["script"] = .string(next.script)
        // Preference set is one atomic update, even when no modules are enabled.
        fields["enabled_modules"] = .array(Skill.ordered(Set(next.enabledModules)).map { .string($0.rawValue) })
        do {
            preferences=next; preferencePending=true
            try local.put(next,for:"preferences"); try local.put(true,for:"preference-pending")
            UNUserNotificationCenter.current().removePendingNotificationRequests(withIdentifiers:["study-reminder"])
            let result=try await api.mutate("PATCH","/v1/preferences",body:.object(fields))
            preferences=try result.decode(Preferences.self); preferencePending=false
            try local.put(preferences,for:"preferences"); try local.put(false,for:"preference-pending")
            await refresh()
        } catch { message="Settings are saved on this device and awaiting synchronization. \(error.localizedDescription)" }
    }
    func start(senseID:String,reviewSkill:Skill?=nil) async {
        guard !preferences.paused,!preferencePending else { message="Synchronize your selected modules before starting a new cycle."; return }
        await perform {
            if try self.local.pending(includeBlocked:true).contains(where:{$0.path=="/v1/cycles"}) { throw APIProblem(code:"pending_creation",message:"A cycle start is awaiting synchronization. Reconnect before creating another.",retryable:true,status:0) }
            let cycle=try await self.api.mutate("/v1/cycles",body:.object(["sense_id":.string(senseID),"expected_preference_revision":.number(Double(self.preferences.revision)),"review_skill":reviewSkill.map { .string($0.rawValue) } ?? .null]))
            try self.local.put(cycle,for:"active-cycle"); self.activeCycle=cycle
        }
    }
    func refreshCycle(_ id:String) async throws -> JSON {
        let result=try await api.request("/v1/cycles/\(id)")
        try local.put(result,for:"active-cycle"); activeCycle=result
        return result
    }
    func cycleAction(_ action:String) async {
        guard let cycle=activeCycle,let id=cycle["id"].string else { return }
        await perform {
            let result=try await self.api.mutate("/v1/cycles/\(id)/\(action)",body:.object(action=="resume" ? ["expected_revision":.number(Double(cycle["revision"].int ?? 0)),"continue_original":.bool(true)] : ["expected_revision":.number(Double(cycle["revision"].int ?? 0))]))
            self.activeCycle=action=="stop" ? nil : result
            try self.local.put(self.activeCycle,for:"active-cycle")
        }
    }
    func perform(_ action:() async throws -> Void) async {
        busy=true; defer { busy=false }
        do { try await action() } catch { message=error.localizedDescription }
    }
    func finishOnboarding() { do { try local.put(true,for:"onboarded"); onboarding=false } catch { message=error.localizedDescription } }
    func scheduleReminder() async {
        guard connectedActive else { return }
        let center=UNUserNotificationCenter.current()
        center.removePendingNotificationRequests(withIdentifiers:["study-reminder"])
        guard !preferencePending,let date=ReminderPolicy.nextDate(now:Date(),preferences:preferences,dueCount:plan["due"].array.count) else { return }
        do {
            guard try await center.requestAuthorization(options:[.alert,.sound]),connectedActive else { return }
            let content=UNMutableNotificationContent(); content.title="Your next practice is ready"; content.body="Continue a short review at a time that works for you."; content.sound = .default
            var calendar=Calendar.current; calendar.timeZone=TimeZone(identifier:preferences.timezone) ?? .current
            let trigger=UNCalendarNotificationTrigger(dateMatching:calendar.dateComponents([.year,.month,.day,.hour,.minute,.timeZone],from:date),repeats:false)
            try await center.add(.init(identifier:"study-reminder",content:content,trigger:trigger))
        } catch { message="The reminder could not be scheduled. Your learning is saved." }
    }
    func signOut() {
        audio.eraseAccountRecordings(authentication.account)
        // Prevent another account inheriting local drafts/cache.
        do { try local.erase();try? FileManager.default.removeItem(at:FileManager.default.temporaryDirectory.appendingPathComponent("learning-export.json")); authentication.signOut();local.useAccount("signed-out"); preferences=Preferences(); activeCycle=nil; catalog=[]; progress = .null; plan = .null; preferencePending=false } catch { message="Local data could not be cleared. Close the app before using another account." }
    }
}
