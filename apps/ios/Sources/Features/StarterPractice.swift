#if DEBUG
import SwiftUI

/// Development rehearsal has its own cache keys and never submits a formal cycle.
enum StarterPresentation {
    static func localized(_ value:JSON, language:String) -> String {
        value[language].string ?? value["en"].string ?? value["zh"].string ?? value.string ?? ""
    }
    static func path(_ entryID:String) throws -> String {
        guard entryID.count==7,entryID.first=="e",entryID.dropFirst().allSatisfy({ $0.isASCII && $0.isNumber }) else { throw URLError(.badURL) }
        return "/v1/dev/starter/"+entryID
    }
    static func cacheKey(entry:JSON,skill:Skill) -> String {
        let module=entry[skill.rawValue]
        let original=legacyCacheKey(entry:entry,skill:skill)
        return module["content_sha256"].string.map { original+":"+$0 } ?? original
    }
    static func legacyCacheKey(entry:JSON,skill:Skill) -> String {
        let module=entry[skill.rawValue]
        return "starter:\(entry["id"].string ?? ""):\(module["id"].string ?? skill.rawValue):\(module["revision"].int ?? 0)"
    }
}

extension APIClient {
    func fetchStarterAudio(entryID:String,checksum:String) async throws -> URL {
        let path=try StarterPresentation.path(entryID)+"/audio"
        guard checksum.count==64,checksum.allSatisfy({ $0.isHexDigit }),store.account==authentication.account else { throw URLError(.badURL) }
        let account=authentication.account
        let key="starter-audio:\(entryID):\(checksum)"
        if let local=try store.mediaURL(key:key) { return local }
        guard var components=URLComponents(url:baseURL,resolvingAgainstBaseURL:false) else { throw URLError(.badURL) }
        components.path=path;components.query=nil;components.fragment=nil
        guard let url=components.url else { throw URLError(.badURL) }
        var request=URLRequest(url:url);request.timeoutInterval=30
        request.setValue("Bearer \(try await authentication.accessToken())",forHTTPHeaderField:"Authorization")
        guard account==authentication.account,account==store.account else { throw URLError(.cancelled) }
        let (data,response)=try await transport.data(for:request)
        guard account==authentication.account,account==store.account else { throw URLError(.cancelled) }
        guard (response as? HTTPURLResponse)?.statusCode==200 else { throw APIProblem(code:"starter_audio_unavailable",message:"The starter audio could not download. Check the development server and retry.",retryable:true,status:503) }
        return try store.storeMedia(key:key,data:data,expectedChecksum:checksum)
    }
}

struct StarterPracticeLink:View {
    var body:some View {
        VStack(alignment:.leading,spacing:10) {
            Label("Development rehearsal",systemImage:"hammer").font(.caption.weight(.semibold)).foregroundStyle(LearningTheme.secondary)
            NavigationLink { StarterPracticeView() } label: { Label("Starter practice · 50 words",systemImage:"play.rectangle").font(.headline).frame(minHeight:44) }
                .accessibilityIdentifier("starter-practice-link")
            Text("Try short listening, reading, speaking and writing exercises. Draft content; no mastery credit.").font(.caption)
        }
    }
}

struct StarterPracticeView:View {
    @EnvironmentObject var model:AppModel
    @State private var entries=[JSON]()
    @State private var query=""
    @State private var includeQuarantined=false
    @State private var failure:String?
    var visible:[JSON] {
        entries.filter { entry in
            (includeQuarantined || entry["quarantined"].bool != true) &&
            (query.isEmpty || ["id","form","pinyin","meaning"].contains { (entry[$0].string ?? "").localizedCaseInsensitiveContains(query) })
        }
    }
    var body:some View {
        List {
            Section {
                Text("Practice any module independently. These short drafts are for testing and self-review; completion does not change your learning progress.")
                Text("\(entries.count) entries loaded · \(visible.count) shown").font(.caption).accessibilityIdentifier("starter-entry-count")
                Toggle("Show quarantined drafts",isOn:$includeQuarantined)
            }
            if let failure {
                Section { Text(failure);AsyncButton(title:"Retry loading starter content") { await load() } }
            }
            ForEach(Array(visible.enumerated()),id:\.offset) { _,entry in
                NavigationLink { StarterEntryView(summary:entry).id(model.authentication.account+":"+(entry["id"].string ?? "")) } label: {
                    VStack(alignment:.leading,spacing:4) {
                        WordRow(form:entry["form"].string ?? "",pinyin:entry["pinyin"].string ?? "",meaning:entry["meaning"].string ?? "")
                        if entry["quarantined"].bool==true { Label("Quarantined draft",systemImage:"exclamationmark.triangle").font(.caption) }
                    }
                }.accessibilityIdentifier("starter-entry-"+(entry["id"].string ?? ""))
            }
        }.navigationTitle("Starter practice").learningScreen()
            .searchable(text:$query,prompt:"Word, pinyin, meaning, or entry ID")
            .task { await load() }.refreshable { await load() }
    }
    func load() async {
        do { entries=try await model.api.cached("/v1/dev/starter")["entries"].array;failure=nil }
        catch { failure="Starter content is unavailable. Start the updated development backend with starter content enabled, then retry. \(error.localizedDescription)" }
    }
}

struct StarterEntryView:View {
    @EnvironmentObject var model:AppModel
    let summary:JSON
    @State private var entry=JSON.null
    @State private var failure:String?
    @State private var acknowledged=false
    var language:String { model.preferences.questionLanguage }
    var body:some View {
        List {
            Section {
                WordHeading(form:summary["form"].string ?? "",pinyin:summary["pinyin"].string ?? "",meaning:summary["meaning"].string ?? "")
                Text((summary["review_status"].string ?? "Draft — human review pending").replacingOccurrences(of:"_",with:" ")).font(.caption)
            }
            if summary["quarantined"].bool==true {
                Section("Quarantined draft") {
                    Text("This entry has unresolved content review issues. Use it only to inspect the prototype.")
                    Toggle("I understand this draft has unresolved issues",isOn:$acknowledged)
                }
            }
            if entry != .null {
                Section("Introduction") {
                    Text(entry["introduction"]["text"].string ?? "")
                    Text(entry["introduction"]["payload"]["example"]["pinyin"].string ?? "")
                    Text(StarterPresentation.localized(entry["introduction"]["payload"]["example"],language:"en"))
                    Text(entry["introduction"]["payload"]["explanation_en"].string ?? "")
                    Button("Hear word pronunciation") { if !model.audio.dictionaryPronunciation(summary["form"].string ?? "") { model.message="Install a Mandarin voice in iOS Settings to hear pronunciation." } }
                }
                Section("Choose a module") {
                    ForEach(Skill.allCases) { skill in
                        NavigationLink { StarterExerciseView(entry:entry,skill:skill) } label: { Label(skill.title,systemImage:skill.symbol) }
                            .disabled(summary["quarantined"].bool==true && !acknowledged)
                            .accessibilityIdentifier("starter-module-"+skill.rawValue)
                    }
                    Text("Listening and reading reuse the same scenario. These are rehearsals, not independent mastery assessments.").font(.caption)
                }
            }
            if let failure { Section { Text(failure);AsyncButton(title:"Retry") { await load() } } }
        }.navigationTitle(summary["form"].string ?? "Starter word").navigationBarTitleDisplayMode(.inline).learningScreen()
            .task { await load() }.onDisappear { model.audio.stopAll() }
    }
    func load() async {
        do { entry=try await model.api.cached(StarterPresentation.path(summary["id"].string ?? ""));failure=nil }
        catch { failure=error.localizedDescription }
    }
}

struct StarterExerciseView:View {
    @EnvironmentObject var model:AppModel
    let entry:JSON
    let skill:Skill
    @State private var selectedAnswer:Int?
    @State private var response=""
    @State private var result=JSON.null
    @State private var played=false
    @State private var recording:URL?
    @State private var localRecordingConsent=false
    @State private var audioState=AudioCoordinator.State.idle
    @State private var failure:String?
    @State private var owner=""
    var module:JSON { entry[skill.rawValue] }
    var payload:JSON { module["payload"] }
    var key:String { StarterPresentation.cacheKey(entry:entry,skill:skill) }
    var language:String { model.preferences.questionLanguage }
    var receptive:Bool { skill == .listening || skill == .reading }
    var question:JSON { payload["questions"].array.first ?? .null }
    var isRecording:Bool { audioState == .recording }
    func localized(_ value:JSON) -> String { StarterPresentation.localized(value,language:language) }
    var body:some View {
        Form {
            Section {
                ExerciseHeading(skill:skill,detail:"\(entry["form"].string ?? "") · \(entry["meaning"].string ?? "")")
                Text(localized(module["instructions"]))
                Text("Draft rehearsal · no mastery credit").font(.caption)
            }
            if receptive { receptiveSections }
            else { productiveSections }
            if let failure { Section { Text(failure).foregroundStyle(.red) } }
            if result != .null { feedbackSections }
        }.navigationTitle("Starter \(skill.title)").navigationBarTitleDisplayMode(.inline).learningScreen().scrollDismissesKeyboard(.interactively)
            .task { restore() }
            .onChange(of:response) { _,value in saveResponse(value) }
            .onReceive(model.audio.$state) { audioState=$0 }
            .onDisappear { saveRecordingAndStop() }
    }
    @ViewBuilder var receptiveSections:some View {
        Section(skill == .listening ? "Listen" : "Read") {
            if skill == .listening {
                Text("Synthetic Mandarin audio for prototype testing.").font(.caption)
                AsyncButton(title:played ? "Replay listening audio" : "Play listening audio") { await playListening() }.buttonStyle(PrimaryActionStyle()).accessibilityIdentifier("starter-play-audio")
                Button("Pause audio") { model.audio.pausePlayback() }
            } else { Text(module["text"].string ?? "").font(.title3).lineSpacing(8).textSelection(.enabled).accessibilityIdentifier("starter-reading-passage") }
        }
        Section("One question") {
            Text(localized(question["prompt"])).accessibilityIdentifier("starter-question")
            ForEach(Array(question["options"].array.enumerated()),id:\.offset) { index,option in
                Button { selectedAnswer=index } label: {
                    AnswerLabel(text:localized(option["text"]),selected:selectedAnswer==index)
                }.buttonStyle(.plain).accessibilityLabel(localized(option["text"])+(selectedAnswer==index ? ", selected" : "")).accessibilityIdentifier("starter-answer-\(index)").disabled(result != .null)
            }
            AsyncButton(title:"Check answer") { await check() }.buttonStyle(PrimaryActionStyle())
                .disabled(selectedAnswer==nil || result != .null || (skill == .listening && !played))
                .accessibilityIdentifier("starter-check-answer")
        }
    }
    @ViewBuilder var productiveSections:some View {
        Section(skill == .speaking ? "Speaking scenario" : "Writing task") {
            if skill == .speaking {
                Text(localized(payload["scenario"])).accessibilityIdentifier("starter-speaking-scenario")
                Text(localized(payload["goal"]))
                Text(localized(payload["opening"]))
            } else {
                Text(localized(payload["task"])).accessibilityIdentifier("starter-writing-task")
                Text(localized(payload["expectations"]))
            }
        }
        if skill == .speaking {
            Section("Record and listen back") {
                Text("Recordings stay on this iPhone. No speech recognition or AI assessment runs in this rehearsal.").font(.caption)
                Toggle("Allow local microphone recording",isOn:$localRecordingConsent)
                if isRecording {
                    Button("Stop recording") { finishRecording() }.accessibilityIdentifier("starter-stop-recording")
                } else {
                    AsyncButton(title:"Record response") { await beginRecording() }.disabled(!localRecordingConsent)
                        .accessibilityIdentifier("starter-record-response")
                }
                if let recording {
                    Button("Play my recording") { do { guard owner==model.authentication.account,owner==model.local.account else { return };try model.audio.play(recording) } catch { failure=error.localizedDescription } }.disabled(isRecording)
                    Button("Delete recording",role:.destructive) { deleteRecording() }.disabled(isRecording)
                }
            }
        }
        Section(skill == .writing ? "Your response" : "Optional typed response") {
            TextEditor(text:$response).frame(minHeight:200).padding(8).accessibilityLabel("Starter response").accessibilityIdentifier("starter-response")
            Text("Your draft is saved on this device. Checking sends typed text to your development server for self-review only.").font(.caption)
            AsyncButton(title:"Show reference and self-review") { await check() }.buttonStyle(PrimaryActionStyle())
                .disabled((response.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty && !(skill == .speaking && recording != nil)) || isRecording)
                .accessibilityIdentifier("starter-self-review")
            Button("Delete typed draft",role:.destructive) { response="";result = .null;do { try model.local.deleteDraft(id:key);try model.local.put(JSON.null,for:key+":result") } catch { failure=error.localizedDescription } }
        }
    }
    @ViewBuilder var feedbackSections:some View {
        Section(receptive ? "Answer feedback" : "Self-review") {
            if receptive {
                Text(result["correct"].bool==true ? "Correct" : "Try the meaning again").font(.headline).accessibilityIdentifier("starter-answer-result")
                Text(localized(result["explanation"]))
                if skill == .listening { Text(result["transcript"].string ?? "").textSelection(.enabled) }
            } else {
                let reference=result["reference"]
                Text("Compare your response with this example. This is self-review, not an AI grade.")
                if skill == .speaking {
                    Text(reference["example_response"]["zh"].string ?? "").font(.title3).accessibilityIdentifier("starter-reference")
                    Text(reference["example_response"]["pinyin"].string ?? "")
                    Text(reference["example_response"]["en"].string ?? "")
                    ForEach(Array(reference["common_mistakes"].array.enumerated()),id:\.offset) { _,mistake in
                        Text("\(mistake["mistake"].string ?? "") → \(mistake["correction"].string ?? "")")
                    }
                } else {
                    Text(reference["reference_response"].string ?? "").font(.title3).accessibilityIdentifier("starter-reference")
                    Text(reference["reference_explanation"].string ?? "")
                    Text("Content and reasoning").font(.headline)
                    rubric(reference["content_guidance"])
                    Text("Vocabulary usage").font(.headline)
                    rubric(reference["usage_guidance"])
                }
            }
            Text("Rehearsal complete. Your normal progress and mastery are unchanged.").font(.caption)
            Button("Practice again") { result = .null;selectedAnswer=nil;played=false;do { try model.local.put(JSON.null,for:key+":result") } catch { failure=error.localizedDescription } }
        }
    }
    func rubric(_ value:JSON) -> some View {
        ForEach(["0","1","2"],id:\.self) { score in Text("\(score): \(value[score].string ?? "")") }
    }
    func restore() {
        owner=model.authentication.account
        do {
            // Preserve existing user work when the server first supplies a content hash.
            // Old answer feedback is intentionally not carried across an unverified revision.
            let legacyKey=StarterPresentation.legacyCacheKey(entry:entry,skill:skill)
            if key != legacyKey,try model.local.get(Bool.self,for:key+":legacy-migrated") != true {
                let draft=try model.local.draft(id:legacyKey)
                if try model.local.draft(id:key).isEmpty,!draft.isEmpty { try model.local.saveDraft(id:key,text:draft) }
                if try model.local.get(String.self,for:key+":recording")==nil,
                   let old=try model.local.get(String.self,for:legacyKey+":recording"),
                   let saved=model.audio.personalRecordingURL(filename:URL(fileURLWithPath:old).lastPathComponent,account:owner) {
                    try model.local.put(saved.path,for:key+":recording")
                }
                try model.local.put(true,for:key+":legacy-migrated")
            }
            response=try model.local.draft(id:key)
            result=(try model.local.get(JSON.self,for:key+":result")) ?? .null
            if let raw=try model.local.get(String.self,for:key+":recording"),!raw.isEmpty,FileManager.default.fileExists(atPath:raw) { recording=URL(fileURLWithPath:raw) }
        } catch { failure=error.localizedDescription }
    }
    func saveResponse(_ value:String) {
        guard owner==model.authentication.account,owner==model.local.account else { return }
        if value.count>4000 { response=String(value.prefix(4000));return }
        do { try model.local.saveDraft(id:key,text:value) } catch { failure="Your draft could not be saved. \(error.localizedDescription)" }
    }
    func playListening() async {
        do {
            let url=try await model.api.fetchStarterAudio(entryID:entry["id"].string ?? "",checksum:module["audio_sha256"].string ?? "")
            guard owner==model.authentication.account,owner==model.local.account else { return }
            try model.audio.play(url);played=true;failure=nil
        } catch { failure=error.localizedDescription }
    }
    func check() async {
        do {
            guard owner==model.authentication.account,owner==model.local.account else { throw URLError(.cancelled) }
            guard let moduleID=module["id"].string,let revision=module["revision"].int,
                  let checksum=module["content_sha256"].string else {
                throw APIProblem(code:"starter_update_required",message:"Reconnect and reload this lesson from the updated server before checking an answer.",retryable:true,status:409)
            }
            var fields:[String:JSON]=["skill":.string(skill.rawValue),"module_id":.string(moduleID),"expected_revision":.number(Double(revision)),"content_sha256":.string(checksum)]
            if receptive { guard let selectedAnswer else { return };fields["answer"] = .number(Double(selectedAnswer)) }
            else { fields["text"] = .string(response);if skill == .speaking { fields["recorded"] = .bool(recording != nil) } }
            let checked=try await model.api.request("POST",StarterPresentation.path(entry["id"].string ?? "")+"/check",body:.object(fields))
            guard owner==model.authentication.account,owner==model.local.account else { throw URLError(.cancelled) }
            try model.local.put(checked,for:key+":result");result=checked;failure=nil
        } catch { failure=error.localizedDescription }
    }
    func beginRecording() async {
        do {
            guard owner==model.authentication.account,owner==model.local.account else { return }
            try await model.audio.beginRecording(consent:localRecordingConsent)
            guard owner==model.authentication.account,owner==model.local.account else { model.audio.stopAll();model.audio.discardRecording(model.audio.recordingURL);return }
            if let previous=recording { model.audio.discardRecording(previous) }
            recording=model.audio.recordingURL
            try model.local.put(recording?.path ?? "",for:key+":recording");failure=nil
        } catch { failure=error.localizedDescription }
    }
    func finishRecording() {
        if isRecording { recording=model.audio.finishRecording() }
        persistRecording()
    }
    func persistRecording() {
        guard owner==model.authentication.account,owner==model.local.account else { return }
        do { try model.local.put(recording?.path ?? "",for:key+":recording") } catch { failure=error.localizedDescription }
    }
    func deleteRecording() {
        if let recording { model.audio.discardRecording(recording) }
        recording=nil;persistRecording()
    }
    func saveRecordingAndStop() {
        if skill == .speaking && isRecording { finishRecording() }
        model.audio.stopAll()
    }
}
#endif
