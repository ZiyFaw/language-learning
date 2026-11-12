import SwiftUI

struct TodayView:View {
    @EnvironmentObject var model:AppModel
    @State private var showCycle=false
    @State private var mismatch=false
    var body:some View {
        List {
            #if DEBUG
            StarterPracticeLink()
            #endif
            Section {
                Text("A little practice, with a clear next step.").font(.title2.bold())
                Text("\(model.preferences.dailyMinutes) minutes · \(model.preferences.enabledModules.map(\.title).joined(separator:", "))")
            }
            if model.preferences.paused { Section { Notice(text:"Structured practice is paused. Enable a module in Settings whenever you're ready. Free conversation and history remain available.",symbol:"pause.circle") } }
            if let raw=model.activeCycle,let cycle=try? raw.decode(Cycle.self),!["completed","incomplete"].contains(cycle.state) {
                Section("Continue your cycle") {
                    Text(cycle.scopeLabel)
                    Text("Your original skill requirements stay the same.").font(.caption)
                    Button("Resume practice") { if cycle.differs(from:model.preferences) { mismatch=true } else { showCycle=true } }.accessibilityIdentifier("resume-cycle")
                }
            }
            Section("Due for review") {
                let due=model.plan["due"].array
                if due.isEmpty { Text("No active-skill reviews are due.") }
                ForEach(Array(due.enumerated()),id:\.offset) { _,item in
                    VStack(alignment:.leading) { Text(item["sense_id"].string ?? "Review");Text(item["required_modules"].array.compactMap(\.string).joined(separator:", ").capitalized).font(.caption);Text(item["reason"].string ?? "A short review helps check what you remember.").font(.caption) }
                    if let senseID=item["sense_id"].string,let name=item["required_modules"].array.first?.string,let skill=Skill(rawValue:name) {
                        AsyncButton(title:"Start short review") { await model.start(senseID:senseID,reviewSkill:skill);showCycle=model.activeCycle != nil }
                    }
                }
            }
            if !model.preferences.paused {
                Section("New vocabulary") {
                    let candidates=model.plan["candidates"].array.compactMap { try? $0.decode(Lexeme.self) }
                    if candidates.isEmpty { Text("No suitable new content is ready. Continue existing work or try free conversation.") }
                    ForEach(Array(model.plan["work"].array.filter { $0["kind"].string=="new" }.enumerated()),id:\.offset) { _,work in
                        if let senseID=work["sense_id"].string,let lexeme=candidates.first(where:{$0.senses.contains(where:{$0.id==senseID})}),let sense=lexeme.senses.first(where:{$0.id==senseID}) {
                            VStack(alignment:.leading) {
                                AsyncButton(title:"Learn \(lexeme.form) · \(sense.meaning)") { await model.start(senseID:senseID);showCycle=model.activeCycle != nil }
                                Text("About \(max(1,(work["estimated_seconds"].int ?? 60)/60)) minutes in this sitting").font(.caption)
                            }
                        }
                    }
                }
            }
        }
        .navigationTitle("Today")
        .refreshable { await model.refresh() }
        .toolbar { if model.busy { ProgressView() } }
        .navigationDestination(isPresented:$showCycle) { CycleScreen() }
        .confirmationDialog("Your selected modules have changed",isPresented:$mismatch,titleVisibility:.visible) {
            Button("Continue original requirements") { Task { await model.cycleAction("resume");showCycle=true } }
            Button("Stop this cycle as incomplete",role:.destructive) { Task { await model.cycleAction("stop");await model.refresh() } }
            Button("Cancel",role:.cancel) {}
        } message: { Text("Previous attempts, including failed results, are preserved. Stopping does not change the cycle's score scope.") }
    }
}
struct VocabularyView:View {
    @EnvironmentObject var model:AppModel
    @State private var query=""
    @State private var edition="All editions"
    @State private var maxRank=10000
    var editions:[String] { ["All editions"]+Array(Set(model.catalog.flatMap(\.classifications).map(\.edition))).sorted() }
    var entries:[Lexeme] {
        model.catalog.filter { item in
            let matches=query.isEmpty || ([item.form]+item.alternateForms+item.pronunciations+item.senses.map(\.meaning)).contains { $0.localizedCaseInsensitiveContains(query) }
            let level=edition=="All editions" || item.classifications.contains { $0.edition==edition }
            return matches && level && (item.frequency.first?.rank ?? 0)<=maxRank
        }
    }
    var body:some View {
        List {
            Section {
                Picker("HSK edition",selection:$edition) { ForEach(editions,id:\.self) { Text($0).tag($0) } }
                Picker("Frequency band",selection:$maxRank) { Text("Top 3,000").tag(3000);Text("Top 5,000").tag(5000);Text("Top 10,000").tag(10000) }
                NavigationLink("Collected vocabulary") { CollectionScreen() }
            }
            ForEach(entries) { entry in NavigationLink { LexemeScreen(entry:entry) } label: {
                VStack(alignment:.leading,spacing:4) { Text(entry.form).font(.title2);if model.preferences.pinyinEnabled { Text(entry.pronunciations.joined(separator:" · ")).foregroundStyle(.secondary) };Text(entry.senses.first?.meaning ?? "") }
            } }
        }.navigationTitle("Vocabulary").searchable(text:$query,prompt:"Characters, pinyin, or meaning").refreshable { await model.refresh() }
    }
}
struct LexemeScreen:View {
    @EnvironmentObject var model:AppModel
    let entry:Lexeme
    @State private var showCycle=false
    var body:some View {
        List {
            Section {
                Text(entry.form).font(.largeTitle.bold());if model.preferences.pinyinEnabled { Text(entry.pronunciations.joined(separator:" · ")) }
                Button("Hear pronunciation",systemImage:"speaker.wave.2") { if !model.audio.dictionaryPronunciation(entry.form) { model.message="A Mandarin dictionary voice is not available on this device." } }
                if !entry.alternateForms.isEmpty { Text("Other forms: \(entry.alternateForms.joined(separator:", "))") }
            }
            ForEach(entry.senses) { sense in
                Section(sense.meaning) {
                    ForEach(sense.usagePatterns,id:\.self) { Text($0) }
                    ForEach(Skill.allCases) { skill in
                        let evidence=model.progress["skills"].array.first { $0["sense_id"].string==sense.id && $0["skill"].string==skill.rawValue }
                        LabeledContent(skill.title+(model.preferences.enabledModules.contains(skill) ? "" : " (inactive)"),value:evidence?["status"].string ?? "Not assessed")
                    }
                    AsyncButton(title:"Practice this meaning") { await model.start(senseID:sense.id);showCycle=model.activeCycle != nil }.disabled(model.preferences.paused)
                }
            }
            Section("Classification and provenance") {
                ForEach(Array(entry.frequency.enumerated()),id:\.offset) { _,frequency in Text("Rank \(frequency.rank) · \(frequency.dataset) \(frequency.version)") }
                ForEach(Array(entry.classifications.enumerated()),id:\.offset) { _,mapping in Text("\(mapping.framework) \(mapping.edition): \(mapping.level ?? "Not listed")") }
                Text("Frequency coverage and HSK coverage describe different aspects of the curriculum.").font(.caption)
            }
        }.navigationTitle(entry.form).navigationDestination(isPresented:$showCycle) { CycleScreen() }
    }
}
struct CollectionScreen:View {
    @EnvironmentObject var model:AppModel
    @State private var entries=[JSON]()
    var body:some View {
        List {
            if entries.isEmpty { Text("Select a word or phrase during assistance to save it here.") }
            ForEach(Array(entries.enumerated()),id:\.offset) { _,entry in
                VStack(alignment:.leading) { Text(entry["span"]["text"].string ?? entry["lexeme_id"].string ?? "Saved lookup");Text(entry["sense_id"].string ?? "Meaning unresolved").font(.caption) }
            }
        }.navigationTitle("Collected vocabulary").task { await model.perform { entries=try await model.api.cached("/v1/vocabulary-queue").array } }
    }
}
