import SwiftUI
import UserNotifications

@main struct LanguageLearningApp: App {
    @State private var model: AppModel?
    @State private var personal: PersonalPracticeModel?
    @State private var showingPersonal: Bool
    @State private var storageFailure: String?
    private static let modeKey = "preferred-practice-mode"

    init() {
        var usePersonal = UserDefaults.standard.string(forKey: Self.modeKey) != "connected"
        #if DEBUG
        let arguments = ProcessInfo.processInfo.arguments
        if arguments.contains("--uitesting") || arguments.contains("--uitesting-signout") { usePersonal = false }
        if arguments.contains("--personal-practice-test") { usePersonal = true }
        #endif
        _showingPersonal = State(initialValue: usePersonal)
        do {
            if usePersonal {
                #if DEBUG
                let testDirectory = arguments.contains("--personal-practice-test")
                    ? FileManager.default.temporaryDirectory.appendingPathComponent("PersonalPracticeUITests", isDirectory: true) : nil
                let practice = try PersonalPracticeModel(directory: testDirectory)
                if arguments.contains("--personal-practice-test") && arguments.contains("--personal-practice-reset") { try practice.reset() }
                #else
                let practice = try PersonalPracticeModel()
                #endif
                _personal = State(initialValue: practice)
            } else {
                #if DEBUG
                if arguments.contains("--uitesting-signout") { Keychain.clear() }
                if arguments.contains("--uitesting"), let subject = ProcessInfo.processInfo.environment["LL_UI_SUBJECT"] {
                    Keychain.clear()
                    try Keychain.save(.init(subject: "development|" + subject, accessToken: "dev:" + subject, expiresAt: Date().addingTimeInterval(86400)))
                }
                #endif
                let store = try LocalStore()
                #if DEBUG
                if arguments.contains("--uitesting"), let subject = ProcessInfo.processInfo.environment["LL_UI_SUBJECT"] {
                    store.useAccount("development|" + subject)
                    try store.put(true, for: "onboarded")
                }
                #endif
                _model = State(initialValue: AppModel(local: store))
            }
        } catch {
            _storageFailure = State(initialValue: error.localizedDescription)
        }
    }

    var body: some Scene {
        WindowGroup {
            if let storageFailure {
                VStack(spacing: 16) {
                    ContentUnavailableView("Practice unavailable", systemImage: "externaldrive.badge.exclamationmark", description: Text(storageFailure))
                    Button("Try again") { switchMode(personal: showingPersonal) }
                    Button(showingPersonal ? "Open connected learning" : "Open personal practice") { switchMode(personal: !showingPersonal) }
                }
            } else if showingPersonal, let personal {
                PersonalPracticeHomeView(onClose: { switchMode(personal: false) })
                    .environmentObject(personal)
            } else if let model {
                RootView(onPersonalPractice: { switchMode(personal: true) })
                    .environmentObject(model).environmentObject(model.authentication).environmentObject(model.api)
            }
        }
    }

    private func switchMode(personal usePersonal: Bool) {
        model?.audio.stopAll()
        personal?.audio.stopAll()
        do {
            if usePersonal && personal == nil { personal = try PersonalPracticeModel() }
            if !usePersonal && model == nil { model = AppModel(local: try LocalStore()) }
            if usePersonal {
                model?.api.stop()
                model?.authentication.suspend()
                model = nil
                UNUserNotificationCenter.current().removePendingNotificationRequests(withIdentifiers: ["study-reminder"])
            }
            showingPersonal = usePersonal
            UserDefaults.standard.set(usePersonal ? "personal" : "connected", forKey: Self.modeKey)
            storageFailure = nil
        } catch { storageFailure = error.localizedDescription }
    }
}
struct RootView:View {
    var onPersonalPractice: () -> Void = {}
    @EnvironmentObject var model:AppModel
    @EnvironmentObject var auth:Authentication
    @EnvironmentObject var api:APIClient
    @Environment(\.scenePhase) private var scenePhase
    var body:some View {
        Group {
            if !auth.signedIn { SignInView(onPersonalPractice: onPersonalPractice) }
            else {
                TabView {
                    NavigationStack { TodayView() }.tabItem { Label("Today",systemImage:"sun.max") }
                    NavigationStack { VocabularyView() }.tabItem { Label("Vocabulary",systemImage:"character.book.closed") }
                    NavigationStack { PracticeView() }.tabItem { Label("Practice",systemImage:"bubble.left.and.bubble.right") }
                    NavigationStack { ProgressScreen() }.tabItem { Label("Progress",systemImage:"chart.bar") }
                    NavigationStack {
                        SettingsView().toolbar {
                            ToolbarItem(placement: .topBarTrailing) {
                                Button("Personal practice", action: onPersonalPractice)
                            }
                        }
                    }.tabItem { Label("Settings",systemImage:"gearshape") }
                }
                .safeAreaInset(edge:.top) {
                    if !api.online || api.pendingCount>0 { Text(!api.online ? "Offline · downloaded practice and drafts are available" : "\(api.pendingCount) changes awaiting synchronization").font(.caption).frame(maxWidth:.infinity).padding(6).background(.thinMaterial).accessibilityIdentifier("sync-status") }
                }
                .sheet(isPresented:$model.onboarding) { NavigationStack { OnboardingView() }.interactiveDismissDisabled() }
            }
        }
        .tint(LearningTheme.accent)
        .task { await model.refresh() }
        .onChange(of:auth.signedIn) { _,signedIn in if signedIn { Task { await model.refresh() } } }
        .onChange(of:scenePhase) { _,phase in if phase == .active { Task { await model.refresh() } } else { model.audio.stopAll() } }
        .alert("Learning update",isPresented:Binding(get:{model.message != nil},set:{if !$0 { model.message=nil }})) { Button("OK",role:.cancel) { model.message=nil } } message: { Text(model.message ?? "") }
    }
}
struct SignInView:View {
    var onPersonalPractice: () -> Void = {}
    @EnvironmentObject var model:AppModel
    @EnvironmentObject var auth:Authentication
    #if DEBUG
    @State private var developmentSubject="learner-1"
    #endif
    var body:some View {
        NavigationStack {
            ScrollView {
                VStack(alignment:.leading,spacing:24) {
                    Image(systemName:"character.bubble.fill").font(.system(size:64)).foregroundStyle(.tint).accessibilityHidden(true)
                    Text("Learn words in context").font(.largeTitle.bold())
                    Text("Build understanding across listening, reading, speaking, and writing. Choose the skills you want to practice and keep your progress across devices.")
                    Button("Practice on this iPhone", action: onPersonalPractice)
                        .accessibilityIdentifier("open-personal-practice")
                    Text("Personal practice includes offline lessons and local history. Connected learning requires a configured service.").font(.caption)
                    AsyncButton(title:"Sign in securely") { await model.perform { try await auth.signIn() } }.buttonStyle(PrimaryActionStyle())
                    DisclosureGroup("Your privacy") { Notice(text:"AI practice requires your consent. Uploaded assessment audio is removed from our service after processing or within 24 hours. Unsent recordings stay protected on this device until sent, deleted, or signed out. You can export or delete your account from Settings.") }
                    #if DEBUG
                    DisclosureGroup("Development server account") {
                        TextField("Account ID",text:$developmentSubject).textInputAutocapitalization(.never).autocorrectionDisabled().accessibilityIdentifier("development-account")
                        Button("Use local development account") { do { try auth.useDevelopmentAccount(developmentSubject) } catch { model.message=error.localizedDescription } }.accessibilityIdentifier("development-sign-in")
                        Text("Available only in Debug builds. The server must explicitly enable development authentication.").font(.caption)
                    }
                    #endif
                }.padding(24).frame(maxWidth:600).frame(maxWidth:.infinity)
            }.navigationTitle("Language Learning").learningScreen()
        }
    }
}
struct OnboardingView: View {
    @EnvironmentObject var model: AppModel
    @State private var level = "beginner"
    @State private var step = 0
    @State private var draft = Preferences()
    @State private var initialized = false
    private let titles = ["Start at your own pace", "Choose your skills", "Make room for learning"]
    var body: some View {
        Form {
            Section {
                Text("Step \(step + 1) of 3").font(.subheadline).foregroundStyle(LearningTheme.secondary)
                ProgressView(value:Double(step + 1),total:3).accessibilityLabel("Setup progress")
                Text(titles[step]).font(.title2.bold())
            }
            if step == 0 {
                Section("Starting knowledge") {
                    Picker("Experience",selection:$level) { Text("Start from the beginning").tag("beginner");Text("Returning learner").tag("returning") }
                    Text("We'll use this to recommend a starting point. You can take an optional starting check later.").font(.callout).foregroundStyle(LearningTheme.secondary)
                }
            } else if step == 1 {
                Section("Practice skills") {
                    ForEach(Skill.allCases) { skill in
                        Toggle(isOn:Binding(get:{draft.enabledModules.contains(skill)},set:{ enabled in
                            var selection=Set(draft.enabledModules)
                            if enabled { selection.insert(skill) } else { selection.remove(skill) }
                            draft.enabledModules=Skill.ordered(selection)
                        })) { Label(skill.title,systemImage:skill.symbol) }
                    }
                    Text(draft.paused ? "Structured practice will be paused. Free conversation remains available." : "Choose any combination. You can change it later in Settings.").font(.callout).foregroundStyle(LearningTheme.secondary)
                }
            } else {
                Section("Daily study time") {
                    Stepper("\(draft.dailyMinutes) minutes",value:$draft.dailyMinutes,in:1...180)
                    Text("You can pause a learning cycle and finish it across several sittings.").font(.callout).foregroundStyle(LearningTheme.secondary)
                }
                Section {
                    AsyncButton(title:"Save and begin") {
                        await model.savePreferences(draft)
                        guard !model.preferencePending else { return }
                        await model.perform {
                            _=try await model.api.mutate("/v1/diagnostic",body:.object(["self_report":.string(level)]))
                            model.finishOnboarding()
                        }
                    }.buttonStyle(PrimaryActionStyle()).accessibilityIdentifier("onboarding-complete")
                }
            }
            if step < 2 { Section { Button("Continue") { step += 1 }.buttonStyle(PrimaryActionStyle()) } }
        }.navigationTitle("Welcome").learningScreen()
        .toolbar { if step > 0 { ToolbarItem(placement:.cancellationAction) { Button("Back") { step -= 1 } } } }
        .task { if !initialized { draft=model.preferences;initialized=true } }
    }
}
