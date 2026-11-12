import SwiftUI

struct PracticeView:View {
    @EnvironmentObject var model:AppModel
    var body:some View {
        ScrollView {
            VStack(alignment:.leading,spacing:24) {
                SectionHeading(title:"Make it a conversation",detail:"Put familiar words to use, and find new ones along the way.")
                VStack(alignment:.leading,spacing:16) {
                    Image(systemName:"bubble.left.and.bubble.right").font(.largeTitle).foregroundStyle(LearningTheme.accent).accessibilityHidden(true)
                    Text("Follow your curiosity").font(.title2.bold())
                    Text("Explore recent vocabulary and your interests. Free conversation stays available when structured modules are paused. It does not grant mastery.").font(.callout).foregroundStyle(LearningTheme.secondary)
                    NavigationLink("Free AI conversation") { ConversationScreen(cycle:nil,mode:"free") }.buttonStyle(PrimaryActionStyle())
                }.learningCard()
                #if DEBUG
                VStack(alignment:.leading,spacing:12) { StarterPracticeLink() }.learningCard()
                #endif
                VStack(alignment:.leading,spacing:16) {
                    SectionHeading(title:"Structured practice")
                    NavigationLink("Optional starting check") { DiagnosticScreen() }
                    if model.activeCycle != nil { NavigationLink("Continue current cycle") { CycleScreen() } }
                    Text("Choose vocabulary from Today to practice your selected skills in order.").font(.callout).foregroundStyle(LearningTheme.secondary)
                }.learningCard()
            }.padding(24).frame(maxWidth:680).frame(maxWidth:.infinity)
        }.navigationTitle("Practice").learningScreen()
    }
}
struct ConversationScreen:View {
    @EnvironmentObject var model:AppModel
    @Environment(\.scenePhase) private var scenePhase
    let cycle:Cycle?
    let mode:String
    @State private var conversation=JSON.null
    @State private var correction="normal"
    @State private var minutes=8
    @State private var manualText=""
    @State private var endWarning=false
    @State private var feedback=""
    @State private var recording:URL?
    @State private var recordingActive=false
    @State private var recoveryRequired=false
    @State private var expiredCreationMissingID=false
    @State private var working=false
    @State private var history=[String]()
    var key:String { "conversation:\(cycle?.id ?? "free"):\(mode)" }
    var closed:Bool { ["completed","ended","closed","incomplete"].contains(conversation["state"].string ?? "") }
    var body:some View {
        ScrollView {
            VStack(alignment:.leading,spacing:20) {
                if !model.preferences.aiConsent || !model.preferences.microphoneConsent {
                    Notice(text:"Speech processing requires microphone permission and consent to third-party AI processing. Enable these in Settings before recording.")
                }
                if conversation == .null {
                    Text(mode=="free" ? "Let the tutor suggest a topic from your recent learning." : "Use the target meaning independently in three distinct opportunities.")
                    Picker("Correction intensity",selection:$correction) { Text("None").tag("none");Text("Light").tag("low");Text("Normal").tag("normal");Text("Detailed").tag("high") }
                    Stepper("Session: \(minutes) minutes",value:$minutes,in:1...30)
                    if expiredCreationMissingID {
                        Notice(text:"An earlier conversation was started, but its saved receipt has expired. Its results are preserved. Starting again may create another free conversation.")
                        Button("Continue without the old receipt") {
                            do { try model.local.forgetExpiredConversationCreation(key:key);expiredCreationMissingID=false }
                            catch { model.message=error.localizedDescription }
                        }
                    }
                    AsyncButton(title:"Start conversation") { await start() }.buttonStyle(PrimaryActionStyle()).disabled(!model.api.online || !model.preferences.aiConsent || expiredCreationMissingID)
                } else {
                    if mode=="guided" { Text("Independent successes: \(conversation["success_count"].int ?? 0) / 3").font(.headline);Text("Assessable opportunities: \(conversation["assessable_count"].int ?? 0)").font(.caption) }
                    Text(conversation["prompt"].string ?? conversation["prompt"]["text"].string ?? "The tutor is preparing your next opportunity.").font(.title2).lineSpacing(8).learningCard()
                    ForEach(conversation["last_tutor_turn"]["glosses"].object.keys.sorted(),id:\.self) { term in
                        LabeledContent(term,value:conversation["last_tutor_turn"]["glosses"][term].string ?? "").accessibilityElement(children:.combine)
                    }
                    AsyncButton(title:"Hear tutor prompt") { await model.perform { try model.audio.play(try await model.api.tutorSpeech(conversation:conversation)) } }
                    if !feedback.isEmpty { Notice(text:feedback) }
                    if closed {
                        Notice(text:mode=="guided" ? "Practice ended. Earlier failed or assisted opportunities remain in your result." : "Conversation ended. Your formal mastery state is unchanged.",symbol:"checkmark.circle")
                        if conversation["summary"]["feedback_pending"].bool==true || conversation["summary"]["feedback_retention_expired"].bool==true { Notice(text:"Some conversation feedback is unavailable. Your recorded learning results are unchanged.") }
                        if let summary=conversation["summary"].string { Text(summary) }
                        else {
                            ForEach(conversation["summary"]["corrections"].array.compactMap(\.string),id:\.self) { Text($0) }
                            ForEach(conversation["summary"]["sense_ids"].array.compactMap(\.string),id:\.self) { senseID in
                                if let entry=model.catalog.first(where:{$0.senses.contains(where:{$0.id==senseID})}) {
                                    NavigationLink("Review \(entry.form)") { LexemeScreen(entry:entry) }
                                    AsyncButton(title:"Collect \(entry.form)") { await model.perform {
                                        guard let id=conversation["id"].string else { return }
                                        _=try await model.api.mutate("/v1/conversations/\(id)/collect",body:.object(["sense_id":.string(senseID)]))
                                        model.message="Vocabulary saved from this conversation."
                                    } }
                                }
                            }
                        }
                        if mode=="free" { Button("Start another conversation") { conversation = .null;try? model.local.put(JSON.null,for:key) } }
                    } else {
                        if recoveryRequired {
                            Notice(text:"This session was interrupted. Reconnect to restore its committed results, then resume explicitly. No result is inferred from time away.")
                            AsyncButton(title:"Recover interrupted session") { await restore() }
                        }
                        if !recoveryRequired,conversation["state"].string=="paused" { AsyncButton(title:"Resume conversation") { await transition("resume") } }
                        RecordingControls(audio:model.audio,consent:model.preferences.aiConsent && model.preferences.microphoneConsent && conversation["state"].string == "active" && !recoveryRequired,working:working) { recording=$0;try? model.local.put($0?.path,for:"recording:\(key)") }
                        if recording != nil {
                            AsyncButton(title:"Send recording") { await sendAudio() }.disabled(working || !model.api.online || recordingActive || recoveryRequired || conversation["state"].string != "active")
                            Button("Delete recording",role:.destructive) { model.audio.discardRecording(recording);recording=nil }
                        }
                        if !model.api.online { Notice(text:"Voice practice needs a connection. Recording is paused; no failure has been added.",symbol:"wifi.slash") }
                        #if DEBUG
                        DisclosureGroup("Development text transport") {
                            TextField("Synthetic transcript",text:$manualText,axis:.vertical).textInputAutocapitalization(.never).accessibilityIdentifier("development-transcript")
                            AsyncButton(title:"Submit development transcript") { await send(text:manualText,audioKey:nil) }.disabled(manualText.isEmpty || recoveryRequired || conversation["state"].string != "active")
                            Text("Testing transport only. This is not a speech assessment.").font(.caption)
                        }
                        #endif
                        HStack {
                            AsyncButton(title:"Pause") { await transition("pause") }
                            Button("End practice") { endWarning=true }
                        }.buttonStyle(.bordered).disabled(recoveryRequired)
                        if mode=="free" { AsyncButton(title:"Change topic") { await send(text:"Please suggest a different topic.",audioKey:nil) } }
                    }
                }
                if !history.isEmpty { DisclosureGroup("Recent feedback") { ForEach(Array(history.enumerated()),id:\.offset) { _,line in Text(line) } } }
            }.padding(24).frame(maxWidth:680).frame(maxWidth:.infinity)
        }.navigationTitle(mode=="free" ? "Free conversation" : "Speaking").navigationBarTitleDisplayMode(.inline).learningScreen()
        .task { await restore() }
        .onReceive(model.audio.$state) { recordingActive=($0 == .recording) }
        .onDisappear { pauseForInterruption() }
        .onChange(of:scenePhase) { _,phase in
            if phase == .active,recoveryRequired { Task { await restore() } }
            else if phase != .active { pauseForInterruption() }
        }
        .confirmationDialog("End with your current result?",isPresented:$endWarning,titleVisibility:.visible) {
            Button("End practice") { Task { await transition("end") } }
            Button("Keep practicing",role:.cancel) {}
        } message: { Text(mode=="guided" ? "Ending before three independent successes records an incomplete goal. Pause instead to resume later." : "Your conversation summary will be saved.") }
    }
    func restore() async {
        if (try? model.local.conversationCreationPending(key:key)) == true {
            await model.api.flush()
            do {
                _=try model.local.restoreConversationCreation(key:key,interrupted:true)
                expiredCreationMissingID=try model.local.conversationCreationReceiptMissingID(key:key)
            }
            catch { model.message=error.localizedDescription;return }
            if expiredCreationMissingID { return }
        }
        guard let saved=try? model.local.get(JSON.self,for:key),let id=saved["id"].string else { return }
        conversation=saved
        recoveryRequired=saved["state"].string=="active" || ((try? model.local.get(Bool.self,for:"recovery:"+key)) ?? false)
        if let path=try? model.local.get(String.self,for:"recording:\(key)"),FileManager.default.fileExists(atPath:path) { recording=URL(fileURLWithPath:path) }
        if recoveryRequired { try? model.local.put(true,for:"recovery:"+key) }
        await model.perform {
            await model.api.flush()
            let path="/v1/conversations/"+id
            let remote=try await model.api.request(path)
            if recoveryRequired {
                // Recovery supersedes uncertain pause/resume controls, never learner turns or an explicit end.
                for operation in try model.local.pending(includeBlocked:true) where operation.path==path+"/pause" || operation.path==path+"/resume" { try model.local.abandon(operation.id) }
                model.api.refreshPending()
            }
            if recoveryRequired,remote["state"].string=="active" {
                let earlier=try model.local.pending(includeBlocked:true).contains { $0.path.hasPrefix(path+"/") && $0.path != path+"/recover" }
                guard !earlier else { throw APIProblem(code:"conversation_sync_pending",message:"Synchronize the saved turn before recovering this session. Earlier results are preserved.",retryable:true,status:0) }
                let revision=remote["revision"].int ?? 0
                conversation=try await model.api.mutate(path+"/recover",body:.object(["expected_revision":.number(Double(revision))]),key:"recover-\(id)-\(revision)")
            } else {
                conversation=remote
                if remote["state"].string != "active" {
                    // The authoritative pause/end already fulfils any uncertain recovery request.
                    for operation in try model.local.pending(includeBlocked:true) where operation.path==path+"/recover" { try model.local.abandon(operation.id) }
                    model.api.refreshPending()
                }
            }
            recoveryRequired=false
            try model.local.put(false,for:"recovery:"+key)
            try model.local.put(conversation,for:key)
        }
    }
    func pauseForInterruption() {
        model.audio.stopAll()
        guard !closed,!recoveryRequired,conversation["state"].string=="active" else { return }
        recoveryRequired=true
        try? model.local.put(true,for:"recovery:"+key)
        Task { await transition("pause") }
    }
    func start() async {
        if (try? model.local.conversationCreationPending(key:key)) == true {
            await restore()
            if conversation != .null { return }
        }
        await model.perform {
            if try model.local.conversationCreationPending(key:key) {
                throw APIProblem(code:"pending_creation",message:"A conversation start is awaiting synchronization. Reconnect to restore it before starting another.",retryable:true,status:0)
            }
            if try model.local.pending(includeBlocked:true).contains(where:{$0.path=="/v1/conversations"}) { throw APIProblem(code:"pending_creation",message:"A conversation start is awaiting synchronization. Reconnect before starting another.",retryable:true,status:0) }
            let body:JSON = .object(["mode":.string(mode),"cycle_id":cycle.map { .string($0.id) } ?? .null,"sense_id":cycle.map { .string($0.senseId) } ?? .null,"correction_intensity":.string(correction),"duration_seconds":.number(Double(minutes*60))])
            let operation=try model.local.stageConversation(key:key,body:body)
            _=try await model.api.mutate("/v1/conversations",body:body,key:operation)
            guard let saved=try model.local.restoreConversationCreation(key:key,interrupted:false) else {
                expiredCreationMissingID=try model.local.conversationCreationReceiptMissingID(key:key)
                if expiredCreationMissingID { return }
                throw APIProblem(code:"creation_pending",message:"The conversation is saved and awaiting synchronization.",retryable:true,status:0)
            }
            conversation=saved
            recoveryRequired=(try model.local.get(Bool.self,for:"recovery:"+key)) ?? false
            if recoveryRequired { await restore() }
        }
    }
    func sendAudio() async {
        guard !recoveryRequired,conversation["state"].string == "active",let recording,let id=conversation["id"].string else { return }
        working=true;defer { working=false }
        do { let audioKey=try await model.api.uploadAudio(recording,conversationID:id);await send(text:"",audioKey:audioKey) }
        catch { model.message=error.localizedDescription }
    }
    func send(text:String,audioKey:String?) async {
        guard !recoveryRequired,conversation["state"].string=="active",let id=conversation["id"].string,let opportunity=conversation["opportunity_id"].string else { return }
        await model.perform {
            conversation=try await model.api.mutate("/v1/conversations/\(id)/turns",body:.object(["expected_revision":.number(Double(conversation["revision"].int ?? 0)),"opportunity_id":.string(opportunity),"text":.string(text),"audio_key":audioKey.map(JSON.string) ?? .null]),key:"turn-\(id)-\(opportunity)")
            try model.local.put(conversation,for:key)
            feedback=conversation["feedback"].string ?? ""
            if !feedback.isEmpty { history.append(feedback) }
            model.audio.discardRecording(recording);recording=nil;manualText=""
            if let cycle { _=try await model.refreshCycle(cycle.id) }
        }
    }
    func transition(_ action:String) async {
        model.audio.stopAll()
        guard let id=conversation["id"].string else { return }
        await model.perform {
            conversation=try await model.api.mutate("/v1/conversations/\(id)/\(action)",body:.object(["expected_revision":.number(Double(conversation["revision"].int ?? 0))]))
            try model.local.put(conversation,for:key)
            recoveryRequired=false;try model.local.put(false,for:"recovery:"+key)
            if let cycle { _=try await model.refreshCycle(cycle.id) }
        }
    }
}
struct RecordingControls:View {
    @ObservedObject var audio:AudioCoordinator
    let consent:Bool
    let working:Bool
    let finished:(URL?) -> Void
    @State private var failure:String?
    var body:some View {
        VStack(alignment:.leading) {
            if audio.state == .recording {
                Label("Recording · \(Int(audio.elapsed)) seconds",systemImage:"record.circle").accessibilityAddTraits(.updatesFrequently)
                Button("Stop recording") { finished(audio.finishRecording()) }.buttonStyle(PrimaryActionStyle())
            } else {
                AsyncButton(title:"Record response") { do { try await audio.beginRecording(consent:consent) } catch { failure=error.localizedDescription } }.buttonStyle(PrimaryActionStyle()).disabled(!consent || working)
            }
            if audio.state == .interrupted { Notice(text:"Recording paused after an interruption. Start a fresh recording or send the saved recording; no result was inferred.");Button("Use saved recording") { finished(audio.recordingURL) } }
            if let failure { Text(failure).font(.caption) }
        }.onChange(of:audio.recordingURL) { _,url in finished(url) }
    }
}
struct WritingScreen:View {
    @EnvironmentObject var model:AppModel
    let cycle:Cycle
    @State private var text=""
    @State private var submission=JSON.null
    @State private var revisionOf:String?
    @State private var saveError:String?
    var key:String { "writing:\(cycle.id):\(revisionOf ?? "first")" }
    var body:some View {
        Form {
            Section("Your writing task") { Text("Use the target meaning in a sentence or short paragraph. Give a reason, explanation, comparison, or justification.");Text("Meaning: \(model.catalog.flatMap(\.senses).first(where:{$0.id==cycle.senseId})?.meaning ?? cycle.senseId)") }
            Section(revisionOf == nil ? "First response" : "Practice revision") {
                TextEditor(text:$text).frame(minHeight:220).padding(8).scrollContentBackground(.hidden).background(LearningTheme.surface,in:RoundedRectangle(cornerRadius:12)).accessibilityLabel("Writing response").disabled(submission != .null)
                if let saveError { Text(saveError).foregroundStyle(.red) }
                Text("Your draft is saved on this device. Grading needs a connection and AI consent.").font(.caption)
                if submission == .null {
                    AsyncButton(title:"Submit for assessment") { await submit() }.buttonStyle(PrimaryActionStyle()).disabled(text.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty || !model.preferences.aiConsent)
                    Button("Delete draft",role:.destructive) { do { try model.local.deleteDraft(id:key);text="" } catch { saveError=error.localizedDescription } }
                }
            }
            if submission != .null {
                if submission["assessment"] == .null {
                    Section { Notice(text:"Assessment is pending. You can leave and return; the first submission is saved.",symbol:"clock");AsyncButton(title:"Check assessment") { await poll() } }
                } else {
                    let assessment=submission["assessment"]
                    Section("Two-dimension assessment") {
                        LabeledContent("Content and reasoning",value:"\(assessment["content_score"].int ?? 0) / 2")
                        LabeledContent("Vocabulary usage",value:"\(assessment["usage_score"].int ?? 0) / 2")
                        Text(assessment["feedback"].string ?? "")
                        Text("Your first result remains unchanged if you revise.").font(.caption)
                        Button("Write a separate revision") { revisionOf=submission["id"].string;submission = .null;try? model.local.saveDraft(id:key,text:text) }
                        if let assessmentID=submission["assessment_id"].string { NavigationLink("Report assessment problem") { ReportScreen(resourceID:assessmentID,kind:"assessment") } }
                    }
                }
            }
        }.navigationTitle("Writing").navigationBarTitleDisplayMode(.inline).learningScreen().scrollDismissesKeyboard(.interactively)
        .task { do { text=try model.local.draft(id:key);submission=(try model.local.get(JSON.self,for:"submission:\(key)")) ?? .null;if submission != .null { await poll() } } catch { saveError=error.localizedDescription } }
        .onChange(of:text) { _,new in do { try model.local.saveDraft(id:key,text:new);saveError=nil } catch { saveError="Draft could not be saved. Free storage before leaving this screen." } }
    }
    func submit() async {
        do {
            let body:JSON = .object(["cycle_id":.string(cycle.id),"text":.string(text),"revision_of":revisionOf.map(JSON.string) ?? .null])
            submission=try model.local.stageWriting(draftID:key,text:text,body:body)
            let result=try await model.api.mutate("/v1/writing-submissions",body:body,key:key)
            submission=result;try model.local.put(submission,for:"submission:\(key)")
        } catch {
            if submission == .null { model.message="The response could not be queued. Keep this draft open, free device storage and retry. \(error.localizedDescription)" }
            else { model.message="Your first response is preserved. Synchronize to receive its assessment. \(error.localizedDescription)" }
        }
    }

    func poll() async {
        if submission["id"].string == nil {
            await model.api.flush()
            if let receipt=try? model.local.get(JSON.self,for:"ack:\(key)") { submission=receipt;try? model.local.put(receipt,for:"submission:\(key)") }
        }
        guard let id=submission["id"].string else { return }
        await model.perform { submission=try await model.api.request("/v1/writing-submissions/\(id)");try model.local.put(submission,for:"submission:\(key)");_=try await model.refreshCycle(cycle.id) }
    }
}
struct ReportScreen:View {
    @EnvironmentObject var model:AppModel
    @Environment(\.dismiss) private var dismiss
    let resourceID:String
    let kind:String
    @State private var reason=""
    var body:some View {
        Form { Text("Explain what seems incorrect. A support operator can inspect retained evidence only under the disclosed support process.");TextEditor(text:$reason).frame(minHeight:180);AsyncButton(title:"Submit report") { await model.perform { _=try await model.api.mutate("/v1/reports",body:.object(["kind":.string(kind),"resource_id":.string(resourceID),"reason":.string(reason)]));dismiss() } }.disabled(reason.isEmpty) }.navigationTitle("Report a problem").learningScreen()
    }
}
