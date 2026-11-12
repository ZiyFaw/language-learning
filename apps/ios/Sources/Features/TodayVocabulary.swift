import SwiftUI

struct TodayView: View {
    @EnvironmentObject var model: AppModel
    @State private var showCycle = false
    @State private var mismatch = false
    private var cycle: Cycle? {
        guard let raw = model.activeCycle, let value = try? raw.decode(Cycle.self),
              !["completed", "incomplete"].contains(value.state) else { return nil }
        return value
    }
    private var due: [JSON] { model.plan["due"].array }
    private var newWork: [JSON] { model.plan["work"].array.filter { $0["kind"].string == "new" } }
    private var candidates: [Lexeme] { model.plan["candidates"].array.compactMap { try? $0.decode(Lexeme.self) } }
    private func word(_ senseID: String) -> Lexeme? {
        (model.catalog + candidates).first { $0.senses.contains { $0.id == senseID } }
    }
    private func title(_ senseID: String) -> String {
        guard let entry = word(senseID) else { return "Vocabulary review" }
        return entry.form + " · " + (entry.senses.first { $0.id == senseID }?.meaning ?? "")
    }
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 24) {
                VStack(alignment: .leading, spacing: 8) {
                    Text("A little practice, every day.").font(.title2.bold())
                    Label("\(model.preferences.dailyMinutes) minutes today", systemImage: "clock").font(.subheadline).foregroundStyle(LearningTheme.secondary)
                    if !model.preferences.paused {
                        Text(model.preferences.enabledModules.map(\.title).joined(separator: " · "))
                            .font(.caption).foregroundStyle(LearningTheme.secondary)
                    }
                }
                if model.preferences.paused {
                    Notice(text: "Structured practice is paused. Enable a module in Settings whenever you're ready. Free conversation and history remain available.", symbol: "pause.circle")
                }
                if let cycle {
                    VStack(alignment: .leading, spacing: 16) {
                        SectionHeading(title: "Pick up where you left off", detail: cycle.scopeLabel)
                        Text(title(cycle.senseId)).font(.title3)
                        Button("Resume practice") {
                            if cycle.differs(from: model.preferences) { mismatch = true } else { showCycle = true }
                        }.buttonStyle(PrimaryActionStyle()).accessibilityIdentifier("resume-cycle")
                    }.learningCard()
                } else if !model.preferences.paused, let next = due.first ?? newWork.first, let senseID = next["sense_id"].string {
                    VStack(alignment: .leading, spacing: 16) {
                        SectionHeading(title: due.isEmpty ? "Your next word" : "A fresh look at familiar words", detail: due.isEmpty ? "Learn in context, at your pace." : "Start with a short review.")
                        Text(title(senseID)).font(.title3)
                        AsyncButton(title: due.isEmpty ? "Begin learning" : "Start short review") {
                            let skill = due.isEmpty ? nil : next["required_modules"].array.first?.string.flatMap(Skill.init(rawValue:))
                            await model.start(senseID: senseID, reviewSkill: skill); showCycle = model.activeCycle != nil
                        }.buttonStyle(PrimaryActionStyle())
                    }.learningCard()
                }
                #if DEBUG
                VStack(alignment: .leading, spacing: 12) {
                    StarterPracticeLink()
                }.learningCard()
                #endif
                VStack(alignment: .leading, spacing: 16) {
                    SectionHeading(title: "Due for review", detail: "\(due.count) planned reviews")
                    if due.isEmpty {
                        Label("You're up to date with active-skill reviews.", systemImage: "checkmark.circle")
                            .font(.subheadline).foregroundStyle(LearningTheme.secondary)
                    }
                    ForEach(Array(due.enumerated()), id: \.offset) { _, item in
                        VStack(alignment: .leading, spacing: 10) {
                            Text(title(item["sense_id"].string ?? "")).font(.headline)
                            Text(item["required_modules"].array.compactMap(\.string).joined(separator: " · ").capitalized)
                                .font(.subheadline).foregroundStyle(LearningTheme.secondary)
                            if let senseID = item["sense_id"].string, let name = item["required_modules"].array.first?.string, let skill = Skill(rawValue: name) {
                                AsyncButton(title: "Review this meaning") { await model.start(senseID: senseID, reviewSkill: skill); showCycle = model.activeCycle != nil }
                                    .buttonStyle(.bordered)
                            }
                        }.learningCard()
                    }
                }
                if !model.preferences.paused {
                    VStack(alignment: .leading, spacing: 16) {
                        SectionHeading(title: "New vocabulary", detail: "Useful words, one meaning at a time.")
                        if newWork.isEmpty {
                            Text("No new vocabulary is planned right now. Continue existing work or explore free conversation.")
                                .font(.subheadline).foregroundStyle(LearningTheme.secondary)
                        }
                        ForEach(Array(newWork.enumerated()), id: \.offset) { _, work in
                            if let senseID = work["sense_id"].string, let entry = word(senseID) {
                                VStack(alignment: .leading, spacing: 12) {
                                    WordRow(form: entry.form, pinyin: model.preferences.pinyinEnabled ? entry.pronunciations.joined(separator: " · ") : "", meaning: entry.senses.first { $0.id == senseID }?.meaning ?? "")
                                    if let seconds = work["estimated_seconds"].int {
                                        Label("About \(max(1, seconds / 60)) minutes in this sitting", systemImage: "clock").font(.caption).foregroundStyle(LearningTheme.secondary)
                                    }
                                    AsyncButton(title: "Learn this meaning") { await model.start(senseID: senseID); showCycle = model.activeCycle != nil }.buttonStyle(.bordered)
                                }.learningCard()
                            }
                        }
                    }
                }
            }.padding(24).frame(maxWidth: 680).frame(maxWidth: .infinity)
        }
        .navigationTitle("Today").learningScreen()
        .refreshable { await model.refresh() }
        .toolbar { if model.busy { ProgressView() } }
        .navigationDestination(isPresented: $showCycle) { CycleScreen() }
        .confirmationDialog("Your selected modules have changed", isPresented: $mismatch, titleVisibility: .visible) {
            Button("Continue original requirements") { Task { await model.cycleAction("resume"); showCycle = true } }
            Button("Stop this cycle as incomplete", role: .destructive) { Task { await model.cycleAction("stop"); await model.refresh() } }
            Button("Cancel", role: .cancel) {}
        } message: { Text("Previous attempts, including failed results, are preserved. Stopping does not change the cycle's score scope.") }
    }
}
struct VocabularyView:View {
    @EnvironmentObject var model:AppModel
    @State private var query=""
    @State private var edition="All editions"
    @State private var maxRank=10000
    @State private var filters=false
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
                NavigationLink("Collected vocabulary") { CollectionScreen() }
            }
            ForEach(entries) { entry in NavigationLink { LexemeScreen(entry:entry) } label: {
                WordRow(form:entry.form,pinyin:model.preferences.pinyinEnabled ? entry.pronunciations.joined(separator:" · ") : "",meaning:entry.senses.first?.meaning ?? "")
            } }
            if entries.isEmpty { ContentUnavailableView("No matching words",systemImage:"magnifyingglass",description:Text("Try another character, pinyin, or meaning, or adjust your filters.")) }
        }.navigationTitle("Vocabulary").learningScreen()
        .toolbar { Button("Filters",systemImage:"line.3.horizontal.decrease") { filters=true }.accessibilityIdentifier("vocabulary-filters") }
        .sheet(isPresented:$filters) {
            NavigationStack {
                Form {
                Picker("HSK edition",selection:$edition) { ForEach(editions,id:\.self) { Text($0).tag($0) } }
                Picker("Frequency band",selection:$maxRank) { Text("Top 3,000").tag(3000);Text("Top 5,000").tag(5000);Text("Top 10,000").tag(10000) }
                    Button("Reset filters") { edition="All editions";maxRank=10000 }
                }.navigationTitle("Vocabulary filters").learningScreen()
                .toolbar { ToolbarItem(placement:.confirmationAction) { Button("Done") { filters=false } } }
            }.presentationDetents([.medium,.large])
        }
        .searchable(text:$query,prompt:"Characters, pinyin, or meaning").refreshable { await model.refresh() }
    }
}
struct LexemeScreen:View {
    @EnvironmentObject var model:AppModel
    let entry:Lexeme
    @State private var showCycle=false
    var body:some View {
        List {
            Section {
                WordHeading(form:entry.form,pinyin:model.preferences.pinyinEnabled ? entry.pronunciations.joined(separator:" · ") : "")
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
            Section { DisclosureGroup("Classification and sources") {
                ForEach(Array(entry.frequency.enumerated()),id:\.offset) { _,frequency in Text("Rank \(frequency.rank) · \(frequency.dataset) \(frequency.version)") }
                ForEach(Array(entry.classifications.enumerated()),id:\.offset) { _,mapping in Text("\(mapping.framework) \(mapping.edition): \(mapping.level ?? "Not listed")") }
                Text("Frequency coverage and HSK coverage describe different aspects of the curriculum.").font(.caption)
            } }
        }.navigationTitle(entry.form).navigationBarTitleDisplayMode(.inline).learningScreen().navigationDestination(isPresented:$showCycle) { CycleScreen() }
    }
}
struct CollectionScreen:View {
    @EnvironmentObject var model:AppModel
    @State private var entries=[JSON]()
    var body:some View {
        List {
            if entries.isEmpty { Text("Select a word or phrase during assistance to save it here.") }
            ForEach(Array(entries.enumerated()),id:\.offset) { _,entry in
                VStack(alignment:.leading) { Text(entry["span"]["text"].string ?? model.catalog.first(where:{$0.id==entry["lexeme_id"].string})?.form ?? "Saved lookup");Text(entry["sense_id"].string == nil ? "Meaning not yet matched" : "Saved from practice").font(.caption).foregroundStyle(LearningTheme.secondary) }
            }
        }.navigationTitle("Collected vocabulary").learningScreen().task { await model.perform { entries=try await model.api.cached("/v1/vocabulary-queue").array } }
    }
}
