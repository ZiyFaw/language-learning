import SwiftUI

struct ComprehensionScreen:View {
    @EnvironmentObject var model:AppModel
    let cycle:Cycle
    let skill:Skill
    @State private var asset:ContentAsset?
    @State private var attempt=JSON.null
    @State private var slot=0
    @State private var answers=[Int?](repeating:nil,count:3)
    @State private var warning=false
    @State private var assisted=false
    @State private var played=false
    @State private var showCollection=false
    @State private var pending=false
    @State private var speed:Float=1
    @State private var replayCount=0
    var currentQuestions:[ContentAsset.Question] { (try? attempt["questions"].decode([ContentAsset.Question].self)) ?? asset?.questions ?? [] }
    var answerKey:String { "answers:"+(attempt["id"].string ?? storageKey) }
    var storageKey:String { "item:\(cycle.id):\(skill.rawValue):\(slot)" }
    var body:some View {
        ScrollView {
            VStack(alignment:.leading,spacing:20) {
                ExerciseHeading(skill:skill,detail:"Item \(slot+1) of 3",detailIdentifier:"item-position")
                ProgressView(value:Double(slot),total:3).accessibilityLabel("Completed items")
                if let asset {
                    if asset.demo { Notice(text:"Development material · not approved for learning pilots") }
                    if skill == .listening && !assisted {
                        Text("Listen to the scenario, then answer the questions.")
                        HStack {
                            AsyncButton(title:played ? "Replay audio" : "Play audio") { await model.perform {
                                guard let key=asset.audioKey else { throw APIProblem(code:"audio_unavailable",message:"This development asset has no reviewed Mandarin audio. Listening remains pending.",retryable:false,status:0) }
                                let url=try await model.api.fetchMedia(key);try model.audio.play(url);model.audio.playbackSpeed(speed);if played { replayCount+=1 }
                                try model.local.put(replayCount,for:"replays:\(attempt["id"].string ?? storageKey)")

                            } }
                            Button("Pause audio") { model.audio.pausePlayback() }
                        }.buttonStyle(.bordered)
                        Picker("Playback speed",selection:$speed) { Text("0.75×").tag(Float(0.75));Text("1×").tag(Float(1));Text("1.25×").tag(Float(1.25)) }.pickerStyle(.segmented).onChange(of:speed) { _,value in model.audio.playbackSpeed(value) }
                    } else { Text(asset.text).font(.title3).lineSpacing(8).textSelection(.enabled).learningCard() }
                    if assisted {
                        Notice(text:"Assistance has been recorded. This item cannot become fresh, unassisted evidence. Continue to a replacement even if you save no words.").accessibilityIdentifier("assistance-state")
                        Button("Select vocabulary") { showCollection=true }
                        AsyncButton(title:"Continue with replacement") { await replacement() }
                    } else {
                        if skill == .reading || played {
                            ForEach(Array(currentQuestions.prefix(3).enumerated()),id:\.element.id) { index,question in
                                VStack(alignment:.leading,spacing:8) {
                                    Text(question.prompt).font(.headline)
                                    ForEach(Array(question.options.enumerated()),id:\.offset) { option,text in
                                        Button { answers[index]=option;try? model.local.put(answers,for:answerKey) } label: {
                                            AnswerLabel(text:text,selected:answers[index]==option)
                                        }.buttonStyle(.plain).disabled(pending || attempt["state"].string=="submitted" || attempt["state"].string=="completed").accessibilityLabel("\(text)\(answers[index]==option ? ", selected" : "")").accessibilityIdentifier("answer-\(index)-\(option)")
                                    }
                                }
                            }
                            if let score=try? attempt["score"].decode(ExactScore.self) {
                                Notice(text:"First submitted result: \(score.numerator) of \(score.denominator) correct.")
                            }
                        }
                        Button("Flag and open assistance",systemImage:"flag") { warning=true }.disabled(pending).accessibilityIdentifier("flag-item")
                    }
                    if attempt["pending_activation"].bool==true { Notice(text:"This downloaded item is open locally. Its language and answers will synchronize in order.") }
                    if pending {
                        Notice(text:"Submission saved on this device. The canonical result is pending synchronization.",symbol:"arrow.triangle.2.circlepath")
                        Text("Provisional: \(zip(answers,currentQuestions).filter { $0.0 == $0.1.answer }.count) of 3 correct. This does not grant mastery.")
                        AsyncButton(title:slot<2 ? "Continue downloaded practice" : "Finish offline practice") { await next() }
                    }
                    AsyncButton(title:"Download module for offline practice") { await downloadModule() }

                } else { ContentUnavailableView("Practice pending",systemImage:"clock",description:Text("No eligible item is currently available. Your completed work is preserved."));AsyncButton(title:"Retry") { await load() } }
            }.padding(24).frame(maxWidth:680).frame(maxWidth:.infinity)
        }.navigationTitle(skill.title).navigationBarTitleDisplayMode(.inline).learningScreen()
        .safeAreaInset(edge:.bottom) {
            if asset != nil,!assisted,!pending,(skill == .reading || played) {
                VStack(spacing:8) {
                    if (try? attempt["score"].decode(ExactScore.self)) != nil {
                        AsyncButton(title:slot<2 ? "Next item" : "Complete module") { await next() }.buttonStyle(PrimaryActionStyle())
                    } else {
                        AsyncButton(title:"Submit answers") { await submit() }.buttonStyle(PrimaryActionStyle())
                        Text("Unanswered questions count as incorrect when submitted.").font(.caption).foregroundStyle(LearningTheme.secondary)
                    }
                }.padding(.horizontal,24).padding(.vertical,12).frame(maxWidth:680).frame(maxWidth:.infinity).background(LearningTheme.background)
            }
        }
        .task { speed=Float(model.preferences.audioSpeed);slot=(try? model.local.get(Int.self,for:"position:\(cycle.id):\(skill.rawValue)")) ?? 0;await load() }
        .onDisappear { model.audio.stopAll() }
        .onReceive(model.audio.$playbackFinished) { finished in
            if finished,skill == .listening,asset != nil { played=true;try? model.local.put(true,for:"played:\(attempt["id"].string ?? storageKey)") }
        }
        .alert("Open assistance?",isPresented:$warning) {
            Button("Cancel",role:.cancel) {}
            Button("Continue") { Task { await reveal() } }
        } message: { Text(skill == .listening ? "The transcript will be revealed and this item replaced, even if you select no words. Submitted scores remain unchanged." : "Vocabulary assistance will open and this item will be replaced, even if you select no words. Submitted scores remain unchanged.") }
        .sheet(isPresented:$showCollection) { if let asset { NavigationStack { VocabularySelection(asset:asset) } } }
    }
    func downloadModule() async {
        await model.perform {
            for index in 0..<3 {
                let cacheKey="item:\(cycle.id):\(skill.rawValue):\(index)"
                let data=try await model.api.request("/v1/cycles/\(cycle.id)")
                let all=data["assets"].array.compactMap { try? $0.decode(ContentAsset.self) }
                let item:ContentAsset
                if let reserved=try model.local.get(JSON.self,for:cacheKey),let existing=all.first(where:{$0.id==reserved["asset_id"].string}) {
                    item=existing
                } else {
                    let eligible=data["eligible_assets"].array.compactMap { try? $0.decode(ContentAsset.self) }.filter { $0.skill==skill }
                    guard let fresh=eligible.first else { throw APIProblem(code:"content_unavailable",message:"No unseen content family is available. Completed work is preserved.",retryable:false,status:0) }
                    item=fresh
                    let started=try await model.api.mutate("/v1/attempts",body:.object(["cycle_id":.string(cycle.id),"skill":.string(skill.rawValue),"asset_id":.string(item.id),"slot":.number(Double(index)),"reserve_only":.bool(true)]))
                    try model.local.put(started,for:cacheKey)
                }
                try model.local.put(item,for:"asset:\(item.id)")
                if let audio=item.audioKey { _=try await model.api.fetchMedia(audio) }
            }
            model.message="Three items are saved for offline practice. Results remain provisional until synchronized."
        }
    }
    func load(preferredID:String?=nil) async {
        await model.perform {
            if preferredID == nil,let saved=try model.local.get(JSON.self,for:storageKey),let savedAsset=try model.local.get(ContentAsset.self,for:"asset:\(saved["asset_id"].string ?? "")") {
                attempt=saved;asset=nil
                if let id=saved["id"].string,model.api.online {
                    do {
                        let remote=try await model.api.request("/v1/attempts/\(id)")
                        if !(saved["pending_activation"].bool==true && remote["state"].string=="reserved") { attempt=remote }
                    }
                    catch let problem as APIProblem { if !problem.retryable { throw problem } }
                    catch { /* A downloaded attempt remains usable offline. */ }
                }
                asset=savedAsset
            } else {
                let cycleData=try await model.api.cached("/v1/cycles/\(cycle.id)")
                let available=cycleData["assets"].array.compactMap { try? $0.decode(ContentAsset.self) }.filter { $0.skill==skill }
                let eligible=cycleData["eligible_assets"].array.compactMap { try? $0.decode(ContentAsset.self) }.filter { $0.skill==skill }
                let selected:ContentAsset?
                if let preferredID { selected=available.first { $0.id==preferredID } }
                else { selected=eligible.first }
                guard let selected else { asset=nil;return }
                asset=nil
                attempt=try await model.api.mutate("/v1/attempts",body:.object(["cycle_id":.string(cycle.id),"skill":.string(skill.rawValue),"asset_id":.string(selected.id),"slot":.number(Double(slot)),"question_language":.string(model.preferences.questionLanguage)]))
                asset=selected
                try model.local.put(selected,for:"asset:\(selected.id)")
            }
            if attempt["state"].string=="reserved" { try await activateReserved() }
            attempt=try model.local.recoverAttempt(attempt)
            pending=attempt["pending_submission"].bool ?? false
            try model.local.put(attempt,for:storageKey)
            let savedAnswers=try model.local.get([Int?].self,for:answerKey)
            answers=(try? attempt["answers"].decode([Int?].self)) ?? savedAnswers ?? [nil,nil,nil]
            assisted=attempt["assisted"].bool ?? false
            replayCount=(try model.local.get(Int.self,for:"replays:\(attempt["id"].string ?? storageKey)")) ?? 0
            played=(try model.local.get(Bool.self,for:"played:\(attempt["id"].string ?? storageKey)")) ?? false
            if skill == .listening,model.preferences.autoplayAudio,!played,!assisted,let audio=asset?.audioKey {
                try model.audio.play(try await model.api.fetchMedia(audio));model.audio.playbackSpeed(speed)
            }
        }
    }
    func activateReserved() async throws {
        guard let asset,let id=attempt["id"].string else { return }
        guard !model.preferencePending else { self.asset=nil;throw APIProblem(code:"preferences_pending",message:"Synchronize your changed settings before opening the next downloaded item. Started items keep their original question language.",retryable:true,status:0) }
        let localized:[ContentAsset.Question]
        do { localized=try asset.questions.map { try $0.localized(model.preferences.questionLanguage) } }
        catch { self.asset=nil;throw error }
        let body:JSON = .object(["expected_revision":.number(Double(attempt["revision"].int ?? 0)),"question_language":.string(model.preferences.questionLanguage),"preference_revision":.number(Double(model.preferences.revision))])
        attempt=try model.local.stageActivation(attempt:attempt,cacheKey:storageKey,questions:try Transport.json(localized),language:model.preferences.questionLanguage,preferenceRevision:model.preferences.revision)
        do { attempt=try await model.api.mutate("/v1/attempts/\(id)/activate",body:body,key:"activate-"+id) }
        catch let problem as APIProblem { if !problem.retryable { self.asset=nil;throw problem } }
        catch { /* The queued activation is replayed before answers for this same attempt. */ }
    }
    func submit() async {
        guard !pending,let id=attempt["id"].string else { return }
        pending=true
        do {
            // Fixed attempt-specific key prevents repeated taps/offline replay from rewriting the first answer.
            attempt=try await model.api.mutate("/v1/attempts/\(id)/answers",body:.object(["expected_revision":.number(Double(attempt["revision"].int ?? 0)),"answers":.array(answers.map { $0.map { .number(Double($0)) } ?? .null }),"replay_count":.number(Double(replayCount)),"playback_speed":.number(Double(speed))]),key:"answer-\(id)")
            try model.local.put(attempt,for:storageKey);pending=false
            if let asset { _=try? await model.api.mutate("/v1/exposures",body:.object(["sense_id":.string(cycle.senseId),"asset_id":.string(asset.id),"kind":.string("consumed")]),key:"consumed-"+id) }
            _=try await model.refreshCycle(cycle.id)
        } catch {
            attempt=(try? model.local.recoverAttempt(attempt)) ?? attempt
            pending=attempt["pending_submission"].bool ?? false
            answers=(try? attempt["answers"].decode([Int?].self)) ?? answers
            model.message=error.localizedDescription
        }
    }
    func reveal() async {
        guard let id=attempt["id"].string else { return }
        // Local irreversible marker is durable before revealing, including offline use.
        do {
            try model.local.stageAssistance(attempt:attempt,cacheKey:storageKey,attemptID:id,revision:attempt["revision"].int ?? 0)
            let result=try await model.api.mutate("/v1/attempts/\(id)/assistance",body:.object(["expected_revision":.number(Double(attempt["revision"].int ?? 0))]),key:"assist-\(id)")
            attempt=result;try model.local.put(result,for:storageKey);assisted=true
        } catch {
            // Assistance remains marked locally; avoid exposing an answer until the operation is queued durably.
            if let saved=try? model.local.get(JSON.self,for:storageKey),saved["assisted"].bool==true { assisted=true;attempt=saved }
            model.message=error.localizedDescription
        }
    }
    func replacement() async {
        guard let replacement=attempt["replacement_asset_id"].string else { model.message="A fresh replacement is not available yet. Synchronize or defer this module; no failure was added.";return }
        assisted=false;answers=[nil,nil,nil];played=false;pending=false
        await load(preferredID:replacement)
    }
    func next() async {
        if slot<2 { slot+=1;try? model.local.put(slot,for:"position:\(cycle.id):\(skill.rawValue)");attempt = .null;asset=nil;answers=[nil,nil,nil];played=false;pending=false;await load() }
        else { await model.perform { _=try await model.refreshCycle(cycle.id) };model.message="Module saved. Return to your cycle to continue." }
    }
}
struct VocabularySelection:View {
    @EnvironmentObject var model:AppModel
    @Environment(\.dismiss) private var dismiss
    let asset:ContentAsset
    @State private var span:TextSpan?
    @State private var chosenSense=""
    var candidates:[(Lexeme,Lexeme.Sense)] {
        model.catalog.flatMap { lexeme in lexeme.senses.compactMap { sense in
            guard let span,lexeme.form==span.text || asset.tokens.contains(where:{$0.span==span && ($0.lexemeIds.contains(lexeme.id) || $0.senseIds.contains(sense.id))}) else { return nil }
            return (lexeme,sense)
        } }
    }
    var body:some View {
        Form {
            Section("Select a word or phrase") { SelectableText(text:asset.text,span:$span) }
            Section("Accessible word selection") {
                ForEach(asset.tokens) { token in Button(token.span.text) { span=token.span;chosenSense="" } }
            }
            if let span {
                Section("Selected: \(span.text)") {
                    Text("Adjust the selection above to choose a longer phrase.").font(.caption)
                    Picker("Intended meaning",selection:$chosenSense) {
                        Text("Save unresolved lookup").tag("")
                        ForEach(candidates,id:\.1.id) { lexeme,sense in Text("\(lexeme.form): \(sense.meaning)").tag(sense.id) }
                    }
                    AsyncButton(title:"Add to vocabulary queue") { await model.perform {
                        let chosen=candidates.first { $0.1.id==chosenSense }
                        _=try await model.api.mutate("/v1/vocabulary-queue",body:.object(["asset_id":.string(asset.id),"span":try Transport.json(span),"lexeme_id":chosen.map { .string($0.0.id) } ?? .null,"sense_id":chosen.map { .string($0.1.id) } ?? .null]))
                        model.message="Vocabulary saved. Repeated selections are deduplicated."
                    } }
                }
            }
        }.navigationTitle("Collect vocabulary").learningScreen().toolbar { Button("Done") { dismiss() } }
    }
}
