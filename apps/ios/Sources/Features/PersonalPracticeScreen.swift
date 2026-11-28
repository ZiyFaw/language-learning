import SwiftUI
import UniformTypeIdentifiers

struct PersonalPracticeHomeView: View {
    @EnvironmentObject private var model: PersonalPracticeModel
    var onClose: (() -> Void)? = nil
    @State private var preferences = PersonalPlanPreferences()
    @State private var navigationID = UUID()
    @State private var preferenceError: String?

    var body: some View {
        TabView {
            NavigationStack { PersonalTodayView(preferences: preferences) }
                .tabItem { Label("Today", systemImage: "sun.max") }
            NavigationStack { PersonalWordsView() }
                .tabItem { Label("Words", systemImage: "character.book.closed") }
            NavigationStack { PersonalHistoryView() }
                .tabItem { Label("History", systemImage: "clock") }
            NavigationStack {
                PersonalSettingsView(preferences: preferences, onUpdate: savePreferences, onReset: resetNavigation, onClose: onClose)
            }
            .tabItem { Label("Settings", systemImage: "gearshape") }
        }
        .id(navigationID)
        .tint(LearningTheme.accent)
        .task {
            do { preferences = try model.local.get(PersonalPlanPreferences.self, for: PersonalPlanPreferences.key) ?? .init() }
            catch { preferenceError = "Your saved practice settings could not be read." }
        }
        .alert("Practice settings", isPresented: Binding(get: { preferenceError != nil }, set: { if !$0 { preferenceError = nil } })) {
            Button("OK", role: .cancel) { preferenceError = nil }
        } message: {
            Text(preferenceError ?? "")
        }
    }

    private func savePreferences(_ next: PersonalPlanPreferences) throws {
        try model.local.put(next, for: PersonalPlanPreferences.key)
        preferences = next
    }

    private func resetNavigation() {
        preferences = .init()
        navigationID = UUID()
    }
}

private struct PersonalPlanPreferences: Codable {
    static let key = "personal-plan-preferences-v1"
    var skills = Skill.allCases
    var dailyGoal = 8
}

private struct PersonalTodayView: View {
    @EnvironmentObject private var model: PersonalPracticeModel
    @Environment(\.scenePhase) private var scenePhase
    let preferences: PersonalPlanPreferences
    @State private var now = Date.now

    private var due: [PersonalExerciseLink] {
        model.dueEntries(now: now).flatMap { entry in
            model.dueSkills(for: entry, now: now).filter(preferences.skills.contains).map {
                PersonalExerciseLink(entry: entry, skill: $0)
            }
        }
    }

    private var newWords: [PersonalNewWord] {
        var capacity = remaining - due.count
        var words: [PersonalNewWord] = []
        for entry in model.entries where capacity > 0 {
            let unpracticed = preferences.skills.filter { model.record(for: entry, skill: $0) == nil }
            let skills = Array(unpracticed.prefix(capacity))
            guard !skills.isEmpty else { continue }
            words.append(PersonalNewWord(entry: entry, skills: skills))
            capacity -= skills.count
        }
        return words
    }

    private var completed: Int { model.completedToday(now: now) }
    private var remaining: Int { max(0, preferences.dailyGoal - completed) }

    var body: some View {
        List {
            Section {
                VStack(alignment: .leading, spacing: 12) {
                    Label("Personal practice", systemImage: "character.bubble.fill")
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(LearningTheme.accent)
                        .accessibilityIdentifier("personal-home")
                    Text("Mandarin in context")
                        .font(.largeTitle.bold())
                        .accessibilityAddTraits(.isHeader)
                    Text("Study offline with short listening, reading, speaking, and writing exercises.")
                    Text("\(model.entries.count) practice words · Draft lessons")
                        .font(.subheadline)
                        .foregroundStyle(LearningTheme.secondary)
                    ProgressView(value: Double(min(completed, preferences.dailyGoal)), total: Double(preferences.dailyGoal)) {
                        Text("\(completed) of \(preferences.dailyGoal) exercises completed today")
                            .font(.subheadline.weight(.medium))
                    }
                    .accessibilityIdentifier("personal-daily-goal")
                }
                .padding(.vertical, 12)
            }
            if let failure = model.storageError {
                Section { Notice(text: failure, symbol: "exclamationmark.circle") }
            }
            if preferences.skills.isEmpty {
                Section { Notice(text: "Today’s plan is paused. Enable a skill in Settings or choose an exercise in Words.", symbol: "pause.circle") }
            } else if remaining == 0 {
                Section {
                    Notice(text: "Daily goal reached. Use Words or History to keep practicing.", symbol: "checkmark.circle")
                }
            } else {
                reviewSection
                if due.count < remaining { newWordSection }
            }
        }
        .navigationTitle("Today")
        .learningScreen()
        .navigationDestination(for: PersonalPlanRoute.self) { route in
            switch route {
            case .review(let id, let skill):
                if let entry = try? model.entry(id: id) { PersonalExerciseView(entry: entry, skill: skill, startReview: true) }
            case .word(let id, let skills):
                if let entry = try? model.entry(id: id) { PersonalWordView(entry: entry, skills: skills) }
            }
        }
        .onAppear { now = .now }
        .onChange(of: scenePhase) { _, phase in if phase == .active { now = .now } }
        .refreshable { now = .now }
    }

    private var reviewSection: some View {
        Section("Due for review") {
            if due.isEmpty {
                Label("You’re up to date with reviews.", systemImage: "checkmark.circle")
                    .foregroundStyle(LearningTheme.secondary)
            }
            ForEach(due.prefix(remaining)) { item in
                NavigationLink(value: PersonalPlanRoute.review(item.entry["id"].string ?? "", item.skill)) {
                    Label("\(item.entry["form"].string ?? "") · \(item.skill.title)", systemImage: item.skill.symbol)
                }
            }
            if due.count > remaining {
                Text("\(due.count - remaining) more due. Find them in History.")
                    .font(.footnote).foregroundStyle(LearningTheme.secondary)
            }
        }
    }

    private var newWordSection: some View {
        Section("New exercises") {
            if newWords.isEmpty {
                Text("You’ve practiced every word with your selected skills.")
                    .foregroundStyle(LearningTheme.secondary)
            }
            ForEach(newWords) { item in
                NavigationLink(value: PersonalPlanRoute.word(item.id, item.skills)) {
                    VStack(alignment: .leading, spacing: 4) {
                        WordRow(form: item.entry["form"].string ?? "", pinyin: item.entry["pinyin"].string ?? "", meaning: item.entry["meaning"].string ?? "")
                        Text(item.skills.map(\.title).joined(separator: " · "))
                            .font(.caption).foregroundStyle(LearningTheme.secondary)
                    }
                }
            }
        }
    }
}

private enum PersonalPlanRoute: Hashable {
    case review(String, Skill)
    case word(String, [Skill])
}

private struct PersonalExerciseLink: Identifiable {
    let entry: JSON
    let skill: Skill
    var id: String { PersonalPracticePresentation.cacheKey(entry: entry, skill: skill) }
}

private struct PersonalNewWord: Identifiable {
    let entry: JSON
    let skills: [Skill]
    var id: String { entry["id"].string ?? "" }
}

private struct PersonalWordsView: View {
    @EnvironmentObject private var model: PersonalPracticeModel
    @State private var query = ""

    private var matchingWords: [JSON] {
        let search = query.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !search.isEmpty else { return model.entries }
        let pinyinSearch = search.foldedPinyin
        return model.entries.filter { entry in
            let matchesText = ["form", "pinyin", "meaning"].contains { field in
                (entry[field].string ?? "").range(of: search, options: [.caseInsensitive, .diacriticInsensitive], locale: .current) != nil
            }
            let matchesPinyin = !pinyinSearch.isEmpty && (entry["pinyin"].string ?? "").foldedPinyin.contains(pinyinSearch)
            return matchesText || matchesPinyin
        }
    }

    var body: some View {
        List {
            if matchingWords.isEmpty {
                ContentUnavailableView.search(text: query)
            } else {
                ForEach(matchingWords.compactMap { entry in entry["id"].string.map { PersonalWordLink(id: $0, entry: entry) } }) { word in
                    NavigationLink { PersonalWordView(entry: word.entry) } label: {
                        WordRow(form: word.entry["form"].string ?? "", pinyin: word.entry["pinyin"].string ?? "", meaning: word.entry["meaning"].string ?? "")
                    }
                    .accessibilityIdentifier("personal-word-\(word.id)")
                }
            }
        }
        .navigationTitle("Words")
        .learningScreen()
        .searchable(text: $query, prompt: "Characters, pinyin, or English")
    }
}

private extension String {
    var foldedPinyin: String {
        folding(options: [.caseInsensitive, .diacriticInsensitive], locale: .current).filter(\.isLetter)
    }
}

private struct PersonalWordLink: Identifiable {
    let id: String
    let entry: JSON
}

private struct PersonalWordView: View {
    @EnvironmentObject private var model: PersonalPracticeModel
    let entry: JSON
    var skills = Skill.allCases
    @State private var audioFailure: String?

    private var example: JSON { entry["introduction"]["payload"]["example"] }
    private var form: String { entry["form"].string ?? "" }

    var body: some View {
        List {
            Section {
                WordHeading(form: form, pinyin: entry["pinyin"].string ?? "", meaning: entry["meaning"].string ?? "")
                Button("Hear this word", systemImage: "speaker.wave.2") {
                    audioFailure = model.audio.dictionaryPronunciation(form) ? nil : "Install a Mandarin voice in iOS Settings to hear this word."
                }
                if let audioFailure { Text(audioFailure).font(.footnote).foregroundStyle(LearningTheme.secondary) }
            }
            Section("Example") {
                VStack(alignment: .leading, spacing: 8) {
                    Text(example["zh"].string ?? "").font(.title3)
                    Text(example["pinyin"].string ?? "").font(.subheadline).foregroundStyle(LearningTheme.secondary)
                    Text(example["en"].string ?? "")
                }
                .textSelection(.enabled)
                Text(entry["introduction"]["payload"]["explanation_en"].string ?? "")
            }
            Section {
                ForEach(skills) { skill in
                    NavigationLink { PersonalExerciseView(entry: entry, skill: skill) } label: {
                        Label(skill.title, systemImage: skill.symbol)
                    }
                    .accessibilityIdentifier("personal-module-\(skill.rawValue)")
                }
            } header: {
                Text("Choose a skill")
            } footer: {
                Text("Listening and reading use the same scenario. These draft exercises are for practice.")
            }
        }
        .navigationTitle(form)
        .navigationBarTitleDisplayMode(.inline)
        .learningScreen()
        .onDisappear { model.audio.stopAll() }
    }
}

private struct PersonalHistoryView: View {
    @EnvironmentObject private var model: PersonalPracticeModel

    private var history: [(key: String, record: PersonalPracticeRecord)] {
        model.history.map { (key: $0.key, record: $0.value) }.sorted {
            if $0.record.lastPracticedAt == $1.record.lastPracticedAt { return $0.key < $1.key }
            return $0.record.lastPracticedAt > $1.record.lastPracticedAt
        }
    }

    var body: some View {
        List {
            Section {
                let count = model.history.values.reduce(0) { $0 + $1.completedCount }
                Text(count == 1 ? "1 completed practice exercise" : "\(count) completed practice exercises")
                    .font(.headline).accessibilityIdentifier("personal-history-count")
                Text("Includes checked answers and saved self-ratings.")
                    .font(.subheadline).foregroundStyle(LearningTheme.secondary)
            }
            if history.isEmpty {
                ContentUnavailableView("No practice yet", systemImage: "clock", description: Text("Finish an exercise to start your history."))
            } else {
                Section("Recent practice") {
                    ForEach(history, id: \.key) { item in
                        PersonalHistoryRow(record: item.record, entry: model.entries.first { $0["id"].string == item.record.entryID })
                    }
                }
            }
        }
        .navigationTitle("History")
        .learningScreen()
    }
}

private struct PersonalHistoryRow: View {
    @EnvironmentObject private var model: PersonalPracticeModel
    let record: PersonalPracticeRecord
    let entry: JSON?

    var body: some View {
        if let entry, model.record(for: entry, skill: record.skill)?.contentSHA256 == record.contentSHA256 {
            NavigationLink { PersonalExerciseView(entry: entry, skill: record.skill) } label: {
                details(showDue: true)
            }
        } else {
            details(showDue: false)
        }
    }

    private func details(showDue: Bool) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Label("\(entry?["form"].string ?? record.entryID) · \(record.skill.title)", systemImage: record.skill.symbol)
                .font(.headline)
            Text("Last practiced \(record.lastPracticedAt.formatted(date: .abbreviated, time: .omitted))")
                .font(.subheadline)
            if showDue {
                Text("Review \(record.dueAt.formatted(date: .abbreviated, time: .shortened))")
                    .font(.caption)
                    .foregroundStyle(LearningTheme.secondary)
            }
        }
        .padding(.vertical, 4)
    }
}

private struct PersonalSettingsView: View {
    @EnvironmentObject private var model: PersonalPracticeModel
    let preferences: PersonalPlanPreferences
    let onUpdate: (PersonalPlanPreferences) throws -> Void
    let onReset: () -> Void
    let onClose: (() -> Void)?
    @State private var confirmDelete = false
    @State private var exportDocument: PersonalHistoryExport?
    @State private var exporting = false
    @State private var failure: String?

    var body: some View {
        Form {
            Section {
                ForEach(Skill.allCases) { skill in
                    Toggle(isOn: Binding(get: { preferences.skills.contains(skill) }, set: { setSkill(skill, enabled: $0) })) {
                        Label(skill.title, systemImage: skill.symbol)
                    }
                    .accessibilityIdentifier("personal-setting-\(skill.rawValue)")
                }
                Stepper("Daily goal: \(preferences.dailyGoal) exercises", value: Binding(get: { preferences.dailyGoal }, set: setDailyGoal), in: 1...20)
                    .accessibilityIdentifier("personal-setting-daily-goal")
            } header: {
                Text("Today’s plan")
            } footer: {
                Text("Choose which skills appear in Today. All exercises are available in Words.")
            }
            Section("Exercises") {
                Picker("Question language", selection: Binding(get: { model.questionLanguage }, set: { language in
                    perform { try model.setQuestionLanguage(language) }
                })) {
                    Text("English").tag("en")
                    Text("简体中文").tag("zh")
                }
                .accessibilityIdentifier("personal-question-language")
            }
            dataSection
            if let onClose {
                Section {
                    Button("Open connected learning", systemImage: "arrow.right.circle", action: onClose)
                } footer: {
                    Text("Connected learning uses a separate account and progress history.")
                }
            }
        }
        .navigationTitle("Settings")
        .learningScreen()
        .alert("Delete personal practice data?", isPresented: $confirmDelete) {
            Button("Delete practice data", role: .destructive) { perform { try model.reset(); onReset() } }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("This removes practice history, saved answers, drafts, recordings, and settings from this device.")
        }
        .alert("Personal practice", isPresented: Binding(get: { failure != nil }, set: { if !$0 { failure = nil } })) {
            Button("OK", role: .cancel) { failure = nil }
        } message: {
            Text(failure ?? "")
        }
        .fileExporter(isPresented: $exporting, document: exportDocument, contentType: .json, defaultFilename: "mandarin-practice-history") { result in
            if case .failure(let error) = result { failure = error.localizedDescription }
            exportDocument = nil
        }
    }

    private var dataSection: some View {
        Section {
            Button("Export practice history", systemImage: "square.and.arrow.up") {
                perform {
                    exportDocument = PersonalHistoryExport(data: try model.exportHistory())
                    exporting = true
                }
            }
            Button(role: .destructive) { confirmDelete = true } label: {
                Label("Delete personal practice data", systemImage: "trash")
            }
            .accessibilityIdentifier("personal-delete-data")
        } header: {
            Text("On-device data")
        } footer: {
            Text("Practice works offline and saves to this device. The history export contains dates and practice counts. Drafts and recordings stay on this device.")
        }
    }

    private func setSkill(_ skill: Skill, enabled: Bool) {
        var selected = Set(preferences.skills)
        if enabled { selected.insert(skill) } else { selected.remove(skill) }
        var next = preferences
        next.skills = Skill.ordered(selected)
        perform { try onUpdate(next) }
    }

    private func setDailyGoal(_ goal: Int) {
        var next = preferences
        next.dailyGoal = goal
        perform { try onUpdate(next) }
    }

    private func perform(_ action: () throws -> Void) {
        do { try action() }
        catch { failure = error.localizedDescription }
    }
}

private struct PersonalHistoryExport: FileDocument {
    static let readableContentTypes: [UTType] = [.json]
    let data: Data

    init(data: Data) { self.data = data }
    init(configuration: ReadConfiguration) throws {
        guard let bytes = configuration.file.regularFileContents else { throw CocoaError(.fileReadCorruptFile) }
        data = bytes
    }
    func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper { FileWrapper(regularFileWithContents: data) }
}

/// One durable screen state per exercise revision. An operation ID and review
/// time survive an interrupted write to history and allow a safe retry.
private struct PersonalExerciseAttempt: Codable {
    var operationID = UUID()
    var answer: Int?
    var response = ""
    var recordingFilename: String?
    var result: JSON?
    var needsReview: Bool?
    var reviewedAt: Date?
    var savedToHistory = false

    private enum CodingKeys: String, CodingKey {
        case operationID = "operationId"
        case answer, response, recordingFilename, result, needsReview, reviewedAt, savedToHistory
    }
}

private struct PersonalExerciseView: View {
    @EnvironmentObject private var model: PersonalPracticeModel
    let entry: JSON
    let skill: Skill
    var startReview = false
    @State private var attempt = PersonalExerciseAttempt()
    @State private var played = false
    @State private var loaded = false
    @State private var visit = UUID()
    @State private var audioState = AudioCoordinator.State.idle
    @State private var microphoneConsent = false
    @State private var pendingRecording: URL?
    @State private var recording: URL?
    @State private var chooseDraft = false
    @State private var openedReview = false
    @State private var failure: String?
    @FocusState private var editingResponse: Bool

    private var module: JSON { entry[skill.rawValue] }
    private var payload: JSON { module["payload"] }
    private var question: JSON { payload["questions"].array.first ?? .null }
    private var key: String { PersonalPracticePresentation.cacheKey(entry: entry, skill: skill) + ":attempt" }
    private var receptive: Bool { skill == .listening || skill == .reading }
    private var isRecording: Bool { audioState == .recording }
    private var canReveal: Bool {
        loaded && !isRecording && attempt.result == nil &&
            (!attempt.response.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || recording != nil)
    }

    var body: some View {
        Form {
            exerciseHeading
            if startReview && loaded && attempt.savedToHistory && !openedReview {
                reviewIntroduction
            } else {
                exerciseContent
            }
            if let failure {
                Section { Text(failure).foregroundStyle(.red).accessibilityIdentifier("personal-exercise-error") }
            }
        }
        .navigationTitle(skill.title)
        .navigationBarTitleDisplayMode(.inline)
        .learningScreen()
        .scrollDismissesKeyboard(.interactively)
        .toolbar {
            ToolbarItemGroup(placement: .keyboard) {
                Spacer()
                Button("Done") { editingResponse = false }
                    .accessibilityIdentifier("personal-done-editing")
            }
        }
        .onAppear { restore() }
        .onReceive(model.audio.$state) { state in audioChanged(state) }
        .onDisappear { leaveExercise() }
        .confirmationDialog("Start another practice attempt?", isPresented: $chooseDraft, titleVisibility: .visible) {
            if !attempt.response.isEmpty {
                Button("Keep typed draft") { restart(keepingDraft: true) }
                Button("Clear typed draft", role: .destructive) { restart(keepingDraft: false) }
            } else {
                Button("Start new attempt", role: .destructive) { restart(keepingDraft: false) }
            }
            Button("Cancel", role: .cancel) {}
        } message: {
            if recording != nil { Text("Starting another attempt deletes the previous recording for this exercise.") }
        }
    }

    @ViewBuilder private var exerciseContent: some View {
        if receptive {
            comprehensionInput
        } else {
            productivePrompt
            if skill == .speaking { recordingInput }
            responseInput
        }
        if let result = attempt.result {
            if receptive { comprehensionFeedback(result) }
            else { PersonalReferenceSection(skill: skill, reference: result["reference"]) }
            reviewActions
        }
    }

    private var reviewIntroduction: some View {
        Section("Due for review") {
            Button("Start review") { prepareRestart() }
                .buttonStyle(PrimaryActionStyle())
            Button("View last practice") { openedReview = true }
        }
    }

    private var exerciseHeading: some View {
        Section {
            ExerciseHeading(skill: skill, detail: entry["form"].string ?? "")
            Text(localized(module["instructions"]))
            Text(receptive ? "Draft exercise" : "Draft exercise · Self-review")
                .font(.caption).foregroundStyle(LearningTheme.secondary)
        }
    }

    @ViewBuilder private var comprehensionInput: some View {
        Section(skill == .listening ? "Listen" : "Read") {
            if skill == .listening {
                Text("Synthetic Mandarin audio").font(.caption).foregroundStyle(LearningTheme.secondary)
                Button(played ? "Replay audio" : "Play audio", systemImage: "speaker.wave.2") { playListening() }
                    .buttonStyle(PrimaryActionStyle())
                    .accessibilityIdentifier("personal-play-audio")
                if audioState == .playing {
                    Button("Pause audio", systemImage: "pause.circle") { model.audio.pausePlayback() }
                }
            } else {
                Text(module["text"].string ?? "")
                    .font(.title3).lineSpacing(8).textSelection(.enabled)
                    .accessibilityIdentifier("personal-reading-passage")
            }
        }
        Section("Question") {
            Text(localized(question["prompt"]))
                .font(.headline)
                .accessibilityIdentifier("personal-question")
            ForEach(Array(question["options"].array.enumerated()), id: \.offset) { index, option in
                let selected = attempt.answer == index
                Button {
                    var next = attempt
                    next.answer = index
                    save(next)
                } label: {
                    AnswerLabel(text: localized(option["text"]), selected: selected)
                }
                .buttonStyle(.plain)
                .accessibilityAddTraits(selected ? .isSelected : [])
                .accessibilityIdentifier("personal-answer-\(index)")
                .accessibilityValue(selected ? "Selected" : "")
                .disabled(!loaded || attempt.result != nil)
            }
            Button("Check answer") { checkAnswer() }
                .buttonStyle(PrimaryActionStyle())
                .disabled(!loaded || attempt.answer == nil || attempt.result != nil || (skill == .listening && !played))
                .accessibilityIdentifier("personal-check-answer")
        }
    }

    private var productivePrompt: some View {
        Section(skill == .speaking ? "Speaking scenario" : "Writing task") {
            if skill == .speaking {
                Text(localized(payload["scenario"])).accessibilityIdentifier("personal-speaking-scenario")
                Text(localized(payload["goal"]))
                Text(localized(payload["opening"])).foregroundStyle(LearningTheme.secondary)
            } else {
                Text(localized(payload["task"])).accessibilityIdentifier("personal-writing-task")
                Text(localized(payload["expectations"])).foregroundStyle(LearningTheme.secondary)
            }
        }
    }

    private var recordingInput: some View {
        Section {
            Toggle("Allow microphone for this exercise", isOn: $microphoneConsent)
                .disabled(!loaded || isRecording || attempt.needsReview != nil)
            if isRecording {
                Button("Stop recording", systemImage: "stop.circle") { finishRecording() }
                    .accessibilityIdentifier("personal-stop-recording")
            } else {
                AsyncButton(title: "Record response") { await beginRecording() }
                    .disabled(!loaded || !microphoneConsent || attempt.needsReview != nil)
                    .accessibilityIdentifier("personal-record-response")
            }
            if let recording {
                Button("Play my recording", systemImage: "play.circle") { playRecording(recording) }.disabled(isRecording)
                Button("Delete recording", role: .destructive) { deleteRecording() }.disabled(isRecording)
            }
        } header: {
            Text("Record and listen back")
        } footer: {
            Text("Your recording stays on this device for self-review.")
        }
    }

    private var responseInput: some View {
        Section {
            TextEditor(text: Binding(get: { attempt.response }, set: { updateResponse($0) }))
                .focused($editingResponse)
                .frame(minHeight: 112)
                .accessibilityLabel(skill == .speaking ? "Optional typed response" : "Your response")
                .accessibilityIdentifier("personal-response")
                .disabled(!loaded || attempt.needsReview != nil)
            Button("Show reference") { revealReference() }
                .buttonStyle(PrimaryActionStyle())
                .disabled(!canReveal)
                .accessibilityIdentifier("personal-show-reference")
        } header: {
            Text(skill == .speaking ? "Optional typed response" : "Your response")
        } footer: {
            Text("Your draft saves on this device as you type.")
        }
    }

    private func comprehensionFeedback(_ result: JSON) -> some View {
        Section("Answer feedback") {
            let correct = result["correct"].bool == true
            Label(correct ? "Correct" : "Keep practicing", systemImage: correct ? "checkmark.circle.fill" : "arrow.clockwise.circle")
                .font(.headline)
                .foregroundStyle(LearningTheme.accent)
                .accessibilityIdentifier("personal-answer-result")
            if let answer = result["answer"].int, question["options"].array.indices.contains(answer) {
                Text("Correct answer: \(localized(question["options"].array[answer]["text"]))")
                    .font(.subheadline.weight(.semibold))
            }
            Text(localized(result["explanation"]))
                .accessibilityIdentifier("personal-answer-explanation")
            if skill == .listening, let transcript = result["transcript"].string {
                Text("Transcript").font(.headline)
                Text(transcript).font(.title3).lineSpacing(8).textSelection(.enabled)
            }
        }
    }

    private var reviewActions: some View {
        Section {
            if attempt.savedToHistory {
                Label("Practice saved", systemImage: "checkmark.circle")
                    .foregroundStyle(LearningTheme.secondary)
                    .accessibilityIdentifier("personal-practice-saved")
                Button("Practice again", systemImage: "arrow.clockwise") { prepareRestart() }
                .accessibilityIdentifier("personal-practice-again")
            } else if attempt.needsReview != nil {
                Button("Retry saving practice") { saveHistory() }
            } else if !receptive {
                Text("How did your response feel?").font(.headline)
                Button("Review again") { rate(needsReview: true) }
                    .accessibilityIdentifier("personal-rate-review")
                Button("Felt comfortable") { rate(needsReview: false) }
                    .accessibilityIdentifier("personal-rate-comfortable")
            }
        }
    }

    private func localized(_ value: JSON) -> String {
        PersonalPracticePresentation.localized(value, language: model.questionLanguage)
    }

    @discardableResult private func save(_ next: PersonalExerciseAttempt) -> Bool {
        do {
            try model.local.put(next, for: key)
            attempt = next
            failure = nil
            return true
        } catch {
            failure = "Your exercise could not be saved. \(error.localizedDescription)"
            return false
        }
    }

    private func restore() {
        do {
            let saved = try model.local.get(PersonalExerciseAttempt.self, for: key) ?? .init()
            if saved.operationID != attempt.operationID { played = false }
            attempt = saved
            loaded = true
            recording = saved.recordingFilename.flatMap { model.audio.personalRecordingURL(filename: $0, account: model.account) }
            if saved.recordingFilename != nil, recording == nil, saved.needsReview == nil {
                var next = saved
                next.recordingFilename = nil
                next.result = nil
                save(next)
            }
            if attempt.needsReview != nil && !attempt.savedToHistory { saveHistory() }
        } catch {
            loaded = false
            attempt = .init()
            recording = nil
            played = false
            failure = "Your saved exercise could not be restored. \(error.localizedDescription)"
        }
    }

    private func playListening() {
        do {
            try model.audio.play(model.audioURL(entry: entry))
            played = true
            failure = nil
        } catch {
            failure = "The listening audio could not play. \(error.localizedDescription)"
        }
    }

    private func checkAnswer() {
        guard let answer = attempt.answer, attempt.result == nil, skill != .listening || played else { return }
        do {
            let checked = try model.check(entry: entry, skill: skill, answer: answer)
            var next = attempt
            next.result = checked
            next.needsReview = checked["correct"].bool != true
            next.reviewedAt = .now
            if save(next) { saveHistory() }
        } catch {
            failure = error.localizedDescription
        }
    }

    private func updateResponse(_ response: String) {
        let bounded = String(response.prefix(4000))
        guard loaded, attempt.needsReview == nil, bounded != attempt.response else { return }
        var next = attempt
        next.response = bounded
        next.result = nil
        save(next)
    }

    private func revealReference() {
        guard canReveal else { return }
        editingResponse = false
        do {
            var next = attempt
            next.result = try model.check(entry: entry, skill: skill, text: attempt.response, recorded: recording != nil)
            save(next)
        } catch {
            failure = error.localizedDescription
        }
    }

    private func rate(needsReview: Bool) {
        guard attempt.result != nil, attempt.needsReview == nil, !isRecording else { return }
        var next = attempt
        next.needsReview = needsReview
        next.reviewedAt = .now
        if save(next) { saveHistory() }
    }

    private func saveHistory() {
        guard let needsReview = attempt.needsReview, let reviewedAt = attempt.reviewedAt else { return }
        do {
            try model.recordPractice(entry: entry, skill: skill, needsReview: needsReview, now: reviewedAt, operationID: attempt.operationID)
            var next = attempt
            next.savedToHistory = true
            save(next)
        } catch {
            failure = "Your practice could not be added to history. \(error.localizedDescription)"
        }
    }

    private func prepareRestart() {
        if attempt.response.isEmpty && recording == nil { restart(keepingDraft: false) }
        else { chooseDraft = true }
    }

    private func restart(keepingDraft: Bool) {
        var next = PersonalExerciseAttempt()
        if keepingDraft { next.response = attempt.response }
        guard removeSavedRecording() else { return }
        guard save(next) else { return }
        model.audio.stopAll()
        played = false
        openedReview = true
    }

    private func beginRecording() async {
        let recordedVisit = visit
        do {
            try await model.audio.beginRecording(consent: microphoneConsent, account: model.account)
            guard let url = model.audio.recordingURL else { return }
            guard recordedVisit == visit, microphoneConsent, attempt.needsReview == nil, !Task.isCancelled else {
                model.audio.stopAll()
                model.audio.discardRecording(url)
                return
            }
            pendingRecording = url
            failure = nil
        } catch is CancellationError {
            return
        } catch {
            if recordedVisit == visit { failure = error.localizedDescription }
        }
    }

    private func finishRecording() {
        guard let url = pendingRecording else { return }
        pendingRecording = nil
        _ = model.audio.finishRecording()
        saveRecording(url)
    }

    private func saveRecording(_ url: URL) {
        let filename = url.lastPathComponent
        guard let checked = model.audio.personalRecordingURL(filename: filename, account: model.account) else {
            model.audio.discardRecording(url)
            failure = "The recording could not be saved. Try recording again."
            return
        }
        var next = attempt
        next.recordingFilename = filename
        next.result = nil
        let oldRecording = recording
        if save(next) {
            recording = checked
            if let oldRecording, oldRecording != checked { model.audio.discardRecording(oldRecording) }
        } else {
            model.audio.discardRecording(checked)
        }
    }

    private func deleteRecording() {
        guard removeSavedRecording() else { return }
        save(PersonalExerciseAttempt(response: attempt.response))
    }

    private func removeSavedRecording() -> Bool {
        guard let recording else { return true }
        model.audio.stopAll()
        do {
            if let verified = model.audio.personalRecordingURL(filename: recording.lastPathComponent, account: model.account) {
                try FileManager.default.removeItem(at: verified)
            }
            self.recording = nil
            return true
        } catch {
            failure = "Your recording could not be deleted. \(error.localizedDescription)"
            return false
        }
    }

    private func playRecording(_ url: URL) {
        do { try model.audio.play(url); failure = nil }
        catch { failure = "The recording could not play. \(error.localizedDescription)" }
    }

    private func audioChanged(_ state: AudioCoordinator.State) {
        audioState = state
        if case .failed(let message) = state {
            failure = message
            if let pendingRecording { model.audio.discardRecording(pendingRecording) }
            pendingRecording = nil
        } else if state != .recording, let pending = pendingRecording {
            pendingRecording = nil
            saveRecording(pending)
        }
    }

    private func leaveExercise() {
        visit = UUID()
        finishRecording()
        model.audio.stopAll()
        microphoneConsent = false
    }
}

private struct PersonalReferenceSection: View {
    let skill: Skill
    let reference: JSON

    var body: some View {
        Section("Self-review") {
            Text("Compare your response with the example.")
                .font(.subheadline).foregroundStyle(LearningTheme.secondary)
            if skill == .speaking { speakingReference }
            else { writingReference }
        }
    }

    @ViewBuilder private var speakingReference: some View {
        let example = reference["example_response"]
        Text(example["zh"].string ?? "").font(.title3).textSelection(.enabled)
            .accessibilityIdentifier("personal-reference")
        Text(example["pinyin"].string ?? "").font(.subheadline).foregroundStyle(LearningTheme.secondary)
        Text(example["en"].string ?? "")
        let mistakes = reference["common_mistakes"].array
        if !mistakes.isEmpty {
            Text("Common corrections").font(.headline)
            ForEach(Array(mistakes.enumerated()), id: \.offset) { _, mistake in
                Text("\(mistake["mistake"].string ?? "") → \(mistake["correction"].string ?? "")")
            }
        }
    }

    @ViewBuilder private var writingReference: some View {
        Text(reference["reference_response"].string ?? "").font(.title3).textSelection(.enabled)
            .accessibilityIdentifier("personal-reference")
        Text(reference["reference_explanation"].string ?? "")
        rubric(title: "Content and reasoning", guidance: reference["content_guidance"])
        rubric(title: "Vocabulary usage", guidance: reference["usage_guidance"])
    }

    private func rubric(title: String, guidance: JSON) -> some View {
        DisclosureGroup(title) {
            ForEach(["2", "1", "0"], id: \.self) { level in
                if let description = guidance[level].string {
                    Text(description).font(.subheadline).padding(.vertical, 4)
                }
            }
        }
    }
}
