import SwiftUI

struct SettingsView:View {
    @EnvironmentObject var model:AppModel
    @State private var draft=Preferences()
    @State private var initialized=false
    @State private var interests=""
    @State private var deleting=false
    @State private var deletingRecordings=false
    @State private var exportURL:URL?
    @State private var storageBytes=0
    var body:some View {
        Form {
            Section("Practice modules") {
                ForEach(Skill.allCases) { skill in
                    Toggle(skill.title,isOn:Binding(get:{draft.enabledModules.contains(skill)},set:{ on in
                        var selection=Set(draft.enabledModules);if on { selection.insert(skill) } else { selection.remove(skill) };draft.enabledModules=Skill.ordered(selection)
                    })).accessibilityIdentifier("module-\(skill.rawValue)")
                }
                Text(draft.paused ? "New structured practice and reminders are paused. Free conversation remains available." : "New cycles use these skills in order. Existing cycles and past results keep their original scope.").font(.caption)
                if model.preferencePending { Notice(text:"These choices are pending sync. If another device changed them, choose which complete set to keep.") }
            }
            Section { DisclosureGroup("Study preferences") {
                Picker("Vocabulary goal",selection:$draft.goalFrequency) { Text("Top 3,000").tag(3000);Text("Top 5,000").tag(5000);Text("Top 10,000").tag(10000) }
                Toggle("Show pinyin",isOn:$draft.pinyinEnabled)
                Picker("Script",selection:$draft.script) { Text("Simplified Chinese").tag("Hans");Text("Traditional · reviewed content pending").tag("Hant") }
                if draft.script=="Hant" { Notice(text:"Traditional forms are preserved in vocabulary details, but a complete traditional-script curriculum is awaiting reviewed mappings. Current exercises remain labeled with their source script.") }
            } }
            Section { DisclosureGroup("Audio") {
                Picker("Audio speed",selection:$draft.audioSpeed) { Text("0.5×").tag(0.5);Text("0.75×").tag(0.75);Text("1×").tag(1.0);Text("1.25×").tag(1.25);Text("1.5×").tag(1.5) }
                Toggle("Automatically play listening audio",isOn:$draft.autoplayAudio)
            } }
            Section { DisclosureGroup("Study schedule and interests") {
                Stepper("Daily study time: \(draft.dailyMinutes) minutes",value:$draft.dailyMinutes,in:1...180)
                Picker("Question language",selection:$draft.questionLanguage) { Text("English").tag("en");Text("Chinese").tag("zh") }
                TextField("Time zone",text:$draft.timezone).textInputAutocapitalization(.never).autocorrectionDisabled()
                Text("Question language changes apply to the next unstarted item.").font(.caption)
                TextField("Interests, separated by commas",text:$interests)
            } }
            Section { DisclosureGroup("Reminders") {
                Toggle("Practice reminders",isOn:$draft.reminders)
                Stepper("Quiet hours start: \(draft.quietStart):00",value:$draft.quietStart,in:0...23)
                Stepper("Quiet hours end: \(draft.quietEnd):00",value:$draft.quietEnd,in:0...23)
                Text("Reminders use acknowledged due work and respect quiet hours \(draft.quietStart):00–\(draft.quietEnd):00 in your selected time zone.").font(.caption)
            } }
            Section { DisclosureGroup("Consent") {
                Toggle("Allow third-party AI processing",isOn:$draft.aiConsent)
                Text("Speech and writing are sent to the configured provider to tutor and assess vocabulary use. Uploaded assessment audio is removed from our service after processing or within 24 hours; submissions and quoted evidence are retained for 30 days. Provider retention depends on deployment configuration.").font(.caption)
                Toggle("Allow microphone practice",isOn:$draft.microphoneConsent)
                Text("iOS asks for microphone permission only when you record. Turning it off preserves your history.").font(.caption)
            } }
            Section { DisclosureGroup("Synchronization") {
                Text(model.preferencePending ? "Changes awaiting sync" : "Your preferences are up to date").accessibilityIdentifier("preference-revision")
                AsyncButton(title:"Synchronize now") { await model.refresh() }
                NavigationLink("Resolve pending operations (\(model.api.pendingCount))") { SyncScreen() }
            } }
            Section { DisclosureGroup("On this device") {
                Text("Downloaded audio: \(ByteCountFormatter.string(fromByteCount:Int64(storageBytes),countStyle:.file))")
                Button("Remove downloaded audio",role:.destructive) { do { try model.local.clearDownloads();storageBytes=0 } catch { model.message=error.localizedDescription } }
                Button("Delete unsent recordings",role:.destructive) { deletingRecordings=true }
                Text("Drafts and unsent recordings are protected on this device and excluded from cache cleanup. They remain until sent, explicitly deleted, or cleared when you sign out. Local drafts are separate from uploaded assessment retention.").font(.caption)
            } }
            Section("Account and privacy") {
                AsyncButton(title:"Export my data") { await model.perform {
                    let result=try await model.api.request("/v1/account/export")
                    let destination=FileManager.default.temporaryDirectory.appendingPathComponent("learning-export.json")
                    try Transport.encoder.encode(result).write(to:destination,options:[.atomic,.completeFileProtection]);exportURL=destination
                } }
                if let exportURL { ShareLink("Share data export",item:exportURL) }
                Button("Delete my account",role:.destructive) { deleting=true }
                Button("Sign out",role:.destructive) { if model.api.pendingCount>0 { model.message="Synchronize or resolve pending work before signing out. Signing out clears local learner data." } else { model.signOut() } }
            }
        }.navigationTitle("Settings").learningScreen()
        .toolbar { ToolbarItem(placement:.confirmationAction) {
            AsyncButton(title:"Save") {
                draft.interests=interests.split(separator:",").map { $0.trimmingCharacters(in:.whitespaces) }.filter { !$0.isEmpty }
                await model.savePreferences(draft);draft=model.preferences
            }.accessibilityLabel("Save preferences").accessibilityIdentifier("save-preferences")
        } }
        .task { if !initialized { draft=model.preferences;interests=draft.interests.joined(separator:", ");initialized=true };storageBytes=(try? model.local.mediaBytes()) ?? 0 }
        .confirmationDialog("Delete recordings saved on this device?",isPresented:$deletingRecordings,titleVisibility:.visible) {
            Button("Delete unsent recordings",role:.destructive) { model.audio.eraseAccountRecordings(model.authentication.account) }
            Button("Keep recordings",role:.cancel) {}
        } message: { Text("Unsent recordings cannot be recovered after deletion. Your submitted assessments and learning history stay intact.") }
        .confirmationDialog("Permanently delete your account?",isPresented:$deleting,titleVisibility:.visible) {
            Button("Delete account and local data",role:.destructive) { Task { await model.perform { _=try await model.api.mutate("/v1/account/deletion",body:.object([:]));model.signOut() } } }
            Button("Cancel",role:.cancel) {}
        } message: { Text("This deletes retained submissions, vocabulary collections and learning history. Backup expiration and provider deletion follow the deployment's disclosed retention policy.") }
    }
}
struct SyncScreen:View {
    @EnvironmentObject var model:AppModel
    @State private var operations=[LocalStore.Pending]()
    var body:some View {
        List {
            Text("Conflict resolution preserves existing cycle requirements and committed answers. A conflicting preference set is never silently combined with another device's choice.").font(.caption)
            ForEach(operations,id:\.id) { operation in
                VStack(alignment:.leading,spacing:8) {
                    Text(operation.path.contains("preferences") ? "Module preferences" : "Saved learning operation").font(.headline)
                    Text(operation.blocked ? "Needs reconciliation: \(operation.error ?? "conflict")" : "Waiting for synchronization")
                    if operation.blocked {
                        if operation.path.contains("preferences") {
                            AsyncButton(title:"Use server preferences") { await model.perform {
                                let remote=try await model.api.request("/v1/preferences");try model.local.abandon(operation.id)
                                model.preferences=try remote.decode(Preferences.self);model.preferencePending=false
                                try model.local.put(model.preferences,for:"preferences");try model.local.put(false,for:"preference-pending");await reload()
                            } }
                            AsyncButton(title:"Keep my complete selection") { await model.perform {
                                let remote=try await model.api.request("/v1/preferences").decode(Preferences.self)
                                let choice=model.preferences;try model.local.abandon(operation.id);model.preferences=remote
                                await model.savePreferences(choice);await reload()
                            } }
                        } else {
                            Text("Your first submitted evidence remains saved. Reload the episode to see the server's canonical result before discarding this duplicate operation.").font(.caption)
                            AsyncButton(title:"Reconcile duplicate with server") { await model.perform {
                                let components=operation.path.split(separator:"/")
                                guard components.count>=3 else { return }
                                let resource="/v1/\(components[1])/\(components[2])"
                                _=try await model.api.request(resource)
                                try model.local.abandon(operation.id);await reload()
                            } }
                        }
                    } else { AsyncButton(title:"Retry") { try? model.local.retry(operation.id);await model.api.flush();await reload() } }
                }
            }
        }.navigationTitle("Pending sync").learningScreen().task { await reload() }.refreshable { await model.api.flush();await reload() }
    }
    func reload() async { operations=(try? model.local.pending(includeBlocked:true)) ?? [];model.api.refreshPending() }
}
struct ProgressScreen:View {
    @EnvironmentObject var model:AppModel
    var body:some View {
        List {
            Section {
                LabeledContent("Mastered in selected skills",value:String(model.progress["selected_mastered_senses"].int ?? model.progress["selected_mastered_senses"].array.count))
                LabeledContent("Mastered across all four skills",value:String(model.progress["all_four_mastered_senses"].int ?? model.progress["all_four_mastered_senses"].array.count))
                LabeledContent("Due for review",value:String(model.plan["due"].array.count))
                Text("Immediate success and delayed confirmation are separate evidence. Changing selected modules never awards new mastery.").font(.caption)
            } header: { Text("Mastery scope").accessibilityIdentifier("mastery-scope") }
            ForEach(Skill.allCases) { skill in
                Section(skill.title+(model.preferences.enabledModules.contains(skill) ? "" : " · Inactive")) {
                    let records=model.progress["skills"].array.filter { $0["skill"].string==skill.rawValue }
                    if records.isEmpty { Text("Not yet assessed") }
                    ForEach(Array(records.enumerated()),id:\.offset) { _,record in
                        VStack(alignment:.leading,spacing:4) {
                            Text(meaningLabel(record["sense_id"].string)).font(.headline)
                            Text(record["status"].string?.replacingOccurrences(of:"_",with:" ").capitalized ?? "Not assessed").foregroundStyle(LearningTheme.secondary)
                            if let due=record["due_at"].string { Text("Due: \(displayDate(due))").font(.caption) }
                            if let mastered=record["mastered_at"].string { Text("Immediate mastery: \(displayDate(mastered))").font(.caption) }
                            if let delayed=record["delayed_confirmed_at"].string { Text("Delayed confirmation: \(displayDate(delayed))").font(.caption) }
                        }
                    }
                }
            }
            Section { DisclosureGroup("Exposure and assessment") {
                ForEach(Array(model.progress["exposure_coverage"].array.enumerated()),id:\.offset) { _,entry in
                    VStack(alignment:.leading) {
                        Text(meaningLabel(entry["sense_id"].string))
                        Text("Served \(entry["served_count"].int ?? 0) · Exposed \(entry["exposed_count"].int ?? 0) · Assessed \(entry["assessed_count"].int ?? 0)").font(.caption)
                    }
                }
            }
            }
            Section { DisclosureGroup("Curriculum coverage") {
                ForEach(Array(model.progress["frequency_coverage"].array.enumerated()),id:\.offset) { _,dataset in
                    VStack(alignment:.leading,spacing:6) {
                        Text("\(dataset["dataset"].string ?? "Frequency dataset") · \(dataset["version"].string ?? "")").font(.headline)
                        ForEach(dataset["selected_skill_coverage"].object.keys.sorted(),id:\.self) { band in
                            let selected=dataset["selected_skill_coverage"][band]
                            let all=dataset["all_four_skill_coverage"][band]
                            Text("Top \(band): \(selected["known"].int ?? 0) / \(selected["total"].int ?? 0) selected-skill entries; \(all["known"].int ?? 0) across all four")
                        }
                        Text(dataset["denominator"].string ?? "Imported catalog coverage").font(.caption)
                    }
                }
                ForEach(Array(model.progress["hsk_coverage"].array.enumerated()),id:\.offset) { _,edition in
                    VStack(alignment:.leading,spacing:6) {
                        Text("HSK \(edition["edition"].string ?? "Unmapped")").font(.headline)
                        ForEach(edition["levels"].object.keys.sorted(),id:\.self) { level in
                            let counts=edition["levels"][level]
                            Text("\(level): \(counts["selected_skills_mastered"].int ?? 0) / \(counts["catalog_entries"].int ?? 0) selected-skill entries; \(counts["all_four_mastered"].int ?? 0) across all four")
                        }
                    }
                }
                Text("Coverage counts use the selected dataset and HSK edition. They are not proficiency certificates.").font(.caption)
            }
            }
        }.navigationTitle("Progress").learningScreen().refreshable { await model.refresh() }
    }
    private func displayDate(_ value:String) -> String {
        let parser=ISO8601DateFormatter()
        parser.formatOptions=[.withInternetDateTime,.withFractionalSeconds]
        var date=parser.date(from:value)
        if date == nil { parser.formatOptions=[.withInternetDateTime];date=parser.date(from:value) }
        return date?.formatted(date:.abbreviated,time:.omitted) ?? value
    }
    private func meaningLabel(_ senseID:String?) -> String {
        guard let senseID,let entry=model.catalog.first(where:{$0.senses.contains(where:{$0.id==senseID})}) else { return "Vocabulary meaning" }
        return entry.form+" · "+(entry.senses.first(where:{$0.id==senseID})?.meaning ?? "")
    }

}
