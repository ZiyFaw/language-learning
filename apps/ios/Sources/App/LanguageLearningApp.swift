import SwiftUI

@main struct LanguageLearningApp:App {
    @State private var model:AppModel?
    private let storageFailure:String?
    init() {
        do {
            #if DEBUG
            if ProcessInfo.processInfo.arguments.contains("--uitesting-signout") { Keychain.clear() }
            if ProcessInfo.processInfo.arguments.contains("--uitesting"),let subject=ProcessInfo.processInfo.environment["LL_UI_SUBJECT"] {
                Keychain.clear();try Keychain.save(.init(subject:"development|"+subject,accessToken:"dev:"+subject,expiresAt:Date().addingTimeInterval(86400)))
            }
            #endif
            let store=try LocalStore()
            #if DEBUG
            if ProcessInfo.processInfo.arguments.contains("--uitesting"),let subject=ProcessInfo.processInfo.environment["LL_UI_SUBJECT"] { store.useAccount("development|"+subject);try store.put(true,for:"onboarded") }
            #endif
            _model=State(initialValue:AppModel(local:store));storageFailure=nil
        }
        catch {
            _model=State(initialValue:nil)
            #if DEBUG
            storageFailure="Initialization failed: \((error as NSError).domain) code \((error as NSError).code). Practice is disabled until credentials and local data can be saved."
            #else
            storageFailure="Local storage could not open. Free device storage and reopen the app. Practice is disabled until data can be saved."
            #endif
        }
    }
    var body:some Scene {
        WindowGroup {
            if let storageFailure { ContentUnavailableView("Storage unavailable",systemImage:"externaldrive.badge.exclamationmark",description:Text(storageFailure)) }
            else if let model { RootView().environmentObject(model).environmentObject(model.authentication).environmentObject(model.api) }
        }
    }
}
struct RootView:View {
    @EnvironmentObject var model:AppModel
    @EnvironmentObject var auth:Authentication
    @EnvironmentObject var api:APIClient
    @Environment(\.scenePhase) private var scenePhase
    var body:some View {
        Group {
            if !auth.signedIn { SignInView() }
            else {
                TabView {
                    NavigationStack { TodayView() }.tabItem { Label("Today",systemImage:"sun.max") }
                    NavigationStack { VocabularyView() }.tabItem { Label("Vocabulary",systemImage:"character.book.closed") }
                    NavigationStack { PracticeView() }.tabItem { Label("Practice",systemImage:"bubble.left.and.bubble.right") }
                    NavigationStack { ProgressScreen() }.tabItem { Label("Progress",systemImage:"chart.bar") }
                    NavigationStack { SettingsView() }.tabItem { Label("Settings",systemImage:"gearshape") }
                }
                .safeAreaInset(edge:.top) {
                    if !api.online || api.pendingCount>0 { Text(!api.online ? "Offline · downloaded practice and drafts are available" : "\(api.pendingCount) changes awaiting synchronization").font(.caption).frame(maxWidth:.infinity).padding(6).background(.thinMaterial).accessibilityIdentifier("sync-status") }
                }
                .sheet(isPresented:$model.onboarding) { NavigationStack { OnboardingView() }.interactiveDismissDisabled() }
            }
        }
        .task { await model.refresh() }
        .onChange(of:auth.signedIn) { _,signedIn in if signedIn { Task { await model.refresh() } } }
        .onChange(of:scenePhase) { _,phase in if phase == .active { Task { await model.refresh() } } else { model.audio.stopAll() } }
        .alert("Learning update",isPresented:Binding(get:{model.message != nil},set:{if !$0 { model.message=nil }})) { Button("OK",role:.cancel) { model.message=nil } } message: { Text(model.message ?? "") }
    }
}
struct SignInView:View {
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
                    AsyncButton(title:"Sign in securely") { await model.perform { try await auth.signIn() } }.buttonStyle(.borderedProminent)
                    Notice(text:"AI practice requires your consent. Uploaded assessment audio is removed from our service after processing or within 24 hours. Unsent recordings stay protected on this device until sent, deleted, or signed out. You can export or delete your account from Settings.")
                    #if DEBUG
                    DisclosureGroup("Development server account") {
                        TextField("Account ID",text:$developmentSubject).textInputAutocapitalization(.never).autocorrectionDisabled().accessibilityIdentifier("development-account")
                        Button("Use local development account") { do { try auth.useDevelopmentAccount(developmentSubject) } catch { model.message=error.localizedDescription } }.accessibilityIdentifier("development-sign-in")
                        Text("Available only in Debug builds. The server must explicitly enable development authentication.").font(.caption)
                    }
                    #endif
                }.padding(24)
            }.navigationTitle("Language Learning")
        }
    }
}
struct OnboardingView:View {
    @EnvironmentObject var model:AppModel
    @State private var level="beginner"
    var body:some View {
        Form {
            Section("Start at your own pace") { Text("All four skills are enabled initially. You can change them independently at any time; your previous results stay intact.") }
            Section("Starting knowledge") {
                Picker("Experience",selection:$level) { Text("Start from the beginning").tag("beginner");Text("Returning learner").tag("returning") }
                Text("This helps recommend a starting point. It does not grant mastery.").font(.caption)
            }
            Section { NavigationLink("Choose practice modules and study time") { SettingsView() } }
            Section {
                AsyncButton(title:"Save and begin") {
                    await model.perform { _=try await model.api.mutate("/v1/diagnostic",body:.object(["self_report":.string(level)]));model.finishOnboarding() }
                }.accessibilityIdentifier("onboarding-complete")
            }
        }.navigationTitle("Welcome")
    }
}
