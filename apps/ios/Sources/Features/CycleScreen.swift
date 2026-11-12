import SwiftUI

struct CycleScreen:View {
    @EnvironmentObject var model:AppModel
    @State private var introductionSeen=false
    @State private var selected:Skill?
    var raw:JSON { model.activeCycle ?? .null }
    var cycle:Cycle? { try? raw.decode(Cycle.self) }
    var entry:Lexeme? { model.catalog.first { $0.senses.contains { $0.id==cycle?.senseId } } }
    var body:some View {
        List {
            if let cycle {
                Section("Learning scope") { Text(cycle.scopeLabel);Text("These skills stay with this cycle when your preferences change.").font(.caption).foregroundStyle(LearningTheme.secondary) }
                Section("Introduction") {
                    WordHeading(form:entry?.form ?? "Your word",pinyin:model.preferences.pinyinEnabled ? entry?.pronunciations.joined(separator:" · ") ?? "" : "",meaning:entry?.senses.first(where:{$0.id==cycle.senseId})?.meaning ?? "")
                    if let text=raw["introduction"]["example"].string { Text(text).font(.title3).lineSpacing(8) }
                    Button("Hear pronunciation",systemImage:"speaker.wave.2") { if let entry,!model.audio.dictionaryPronunciation(entry.form) { model.message="A Mandarin dictionary voice is not available on this device." } }
                    Text("Viewing this introduction records exposure. It does not count as a successful assessment.").font(.caption)
                    if !introductionSeen { AsyncButton(title:"Begin practice") { await model.perform {
                        _=try await model.api.mutate("/v1/exposures",body:.object(["sense_id":.string(cycle.senseId),"kind":.string("introduction")]))
                        try model.local.put(true,for:"introduced:\(cycle.id)");introductionSeen=true
                    } }.buttonStyle(PrimaryActionStyle()) }
                }
                Section("Required modules") {
                    ForEach(cycle.requiredModules) { skill in
                        let result=raw["results"].array.first { $0["skill"].string==skill.rawValue }
                        Button { selected=skill } label: {
                            HStack { Label(skill.title,systemImage:skill.symbol);Spacer();Text(result?["terminal"].bool==true ? "Assessed" : (!introductionSeen || previousPending(skill,cycle:cycle) ? "Up next" : "Continue")).foregroundStyle(.secondary) }
                        }.disabled(!introductionSeen || previousPending(skill,cycle:cycle)).accessibilityIdentifier("cycle-module-\(skill.rawValue)")
                    }
                }
                if raw["result"] != .null { Section("Result for \(cycle.scopeLabel)") { ResultSummary(result:raw["result"]);Text("An immediate result is separate from delayed retention.").font(.caption) } }
                Section { AsyncButton(title:"Pause this cycle") { await model.cycleAction("pause") };AsyncButton(title:"Refresh pending results") { await model.perform { _=try await model.refreshCycle(cycle.id) } } }
            } else { Text("Choose a vocabulary meaning from Today to begin.") }
        }
        .navigationTitle("Your learning cycle").navigationBarTitleDisplayMode(.inline).learningScreen()
        .task { if let cycle { introductionSeen=(try? model.local.get(Bool.self,for:"introduced:\(cycle.id)")) ?? false } }
        .navigationDestination(item:$selected) { skill in
            if let cycle {
                switch skill {
                case .listening,.reading: ComprehensionScreen(cycle:cycle,skill:skill)
                case .speaking: ConversationScreen(cycle:cycle,mode:"guided")
                case .writing: WritingScreen(cycle:cycle)
                }
            }
        }
    }
    func previousPending(_ skill:Skill,cycle:Cycle) -> Bool {
        let preceding=cycle.requiredModules.prefix { $0 != skill }
        return preceding.contains { earlier in !raw["results"].array.contains { $0["skill"].string==earlier.rawValue && $0["terminal"].bool==true } }
    }
}
struct ResultSummary:View {
    let result:JSON
    var body:some View {
        VStack(alignment:.leading,spacing:16) {
            Label("Your result",systemImage:"checkmark.seal").font(.headline).foregroundStyle(LearningTheme.accent)
            if let score=try? result["score"].decode(ExactScore.self) { Text(score.display).font(.largeTitle.bold()) }
            Text(result["classification"].string?.replacingOccurrences(of:"_",with:" ").capitalized ?? "Awaiting assessment")
            Text("Assessed skills: \(result["score_scope"].array.compactMap(\.string).joined(separator:", "))")
            if !result["weak_skills"].array.isEmpty { Text("A short follow-up is due for \(result["weak_skills"].array.compactMap(\.string).joined(separator:", ")).") }
        }
    }
}
