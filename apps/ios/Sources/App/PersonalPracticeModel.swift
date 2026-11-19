import Foundation
import SwiftUI

@MainActor final class PersonalPracticeModel: ObservableObject {
    private static let progressKey = "personal-practice-progress-v1"
    private static let questionLanguageKey = "personal-practice-question-language"

    let account: String
    let library: PersonalPracticeLibrary
    let local: LocalStore
    let audio = AudioCoordinator()
    var entries: [JSON] { library.availableEntries }

    private let removeRecordings: ((String) throws -> Void)?
    private var progress = PersonalPracticeProgress()
    @Published private(set) var history: [String: PersonalPracticeRecord] = [:]
    @Published private(set) var questionLanguage = "en"
    @Published private(set) var storageError: String?

    convenience init(bundle: Bundle = .main, directory: URL? = nil) throws {
        let library = try PersonalPracticeLibrary(bundle: bundle)
        let account = directory.map { Self.isolatedAccount(for: $0) } ?? "personal-practice"
        let storageDirectory = try directory ?? FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask, appropriateFor: nil, create: true)
            .appendingPathComponent("PersonalPractice", isDirectory: true)
        try self.init(library: library, directory: storageDirectory, account: account, removeRecordings: nil)
    }

    convenience init(catalogURL: URL, audioDirectory: URL, directory: URL, removeRecordings: ((String) throws -> Void)? = nil) throws {
        let library = try PersonalPracticeLibrary(catalogURL: catalogURL, audioDirectory: audioDirectory)
        try self.init(library: library, directory: directory, account: Self.isolatedAccount(for: directory), removeRecordings: removeRecordings)
    }

    private init(library: PersonalPracticeLibrary, directory: URL, account: String, removeRecordings: ((String) throws -> Void)?) throws {
        self.library = library
        self.account = account
        self.removeRecordings = removeRecordings
        local = try LocalStore(directory: directory, account: account)
        do {
            progress = try loadProgress()
            history = progress.records
            let savedLanguage = try local.get(String.self, for: Self.questionLanguageKey) ?? "en"
            guard Self.supportsQuestionLanguage(savedLanguage) else { throw PersonalPracticeError.invalidHistory }
            questionLanguage = savedLanguage
        } catch {
            storageError = PersonalPracticeError.invalidHistory.localizedDescription
        }
    }

    func entry(id: String) throws -> JSON {
        try library.entry(id: id)
    }

    func audioURL(entry: JSON) throws -> URL {
        try library.audioURL(entry: entry)
    }

    func check(entry: JSON, skill: Skill, answer: Int? = nil, text: String = "", recorded: Bool = false) throws -> JSON {
        try library.check(entry: entry, skill: skill, answer: answer, text: text, recorded: recorded)
    }

    func setQuestionLanguage(_ language: String) throws {
        try requireReadableStorage()
        guard Self.supportsQuestionLanguage(language) else { throw PersonalPracticeError.invalidQuestionLanguage }
        try local.put(language, for: Self.questionLanguageKey)
        questionLanguage = language
    }

    func recordPractice(entry: JSON, skill: Skill, needsReview: Bool, now: Date = .now, operationID: UUID = UUID()) throws {
        let current = try library.currentEntry(entry, skill: skill)
        try requireReadableStorage()
        var saved = try loadProgress()
        if try saved.record(entry: current, skill: skill, needsReview: needsReview, now: now, operationID: operationID) {
            try local.put(saved, for: Self.progressKey)
        }
        progress = saved
        history = saved.records
    }

    func record(for entry: JSON, skill: Skill) -> PersonalPracticeRecord? {
        guard let current = try? library.currentEntry(entry, skill: skill) else { return nil }
        return history[PersonalPracticePresentation.cacheKey(entry: current, skill: skill)]
    }

    func completedToday(now: Date = .now) -> Int {
        progress.completedToday(now: now)
    }

    func dueEntries(now: Date = .now) -> [JSON] {
        entries.enumerated().compactMap { index, entry -> (index: Int, entry: JSON, dueAt: Date)? in
            guard let dueAt = Skill.allCases.compactMap({ record(for: entry, skill: $0)?.dueAt }).min(), dueAt <= now else { return nil }
            return (index, entry, dueAt)
        }.sorted { lhs, rhs in
            lhs.dueAt == rhs.dueAt ? lhs.index < rhs.index : lhs.dueAt < rhs.dueAt
        }.map { $0.entry }
    }

    func dueSkills(for entry: JSON, now: Date = .now) -> [Skill] {
        Skill.allCases.filter { skill in
            guard let record = record(for: entry, skill: skill) else { return false }
            return record.dueAt <= now
        }
    }

    func exportHistory() throws -> Data {
        try requireReadableStorage()
        let saved = try loadProgress()
        let export = HistoryExport(
            sourceCommit: library.sourceCommit,
            questionLanguage: questionLanguage,
            records: saved.records.sorted { $0.key < $1.key }.map(\.value)
        )
        let encoder = Transport.encoder
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        return try encoder.encode(export)
    }

    func reset() throws {
        if let removeRecordings {
            try removeRecordings(account)
        } else {
            try audio.erasePersonalRecordings(account)
        }
        try local.erase()
        progress = PersonalPracticeProgress()
        history = [:]
        questionLanguage = "en"
        storageError = nil
    }

    private func requireReadableStorage() throws {
        guard storageError == nil else { throw PersonalPracticeError.invalidHistory }
    }

    private func loadProgress() throws -> PersonalPracticeProgress {
        let saved = try local.get(PersonalPracticeProgress.self, for: Self.progressKey) ?? PersonalPracticeProgress()
        try saved.validate()
        return saved
    }

    private static func supportsQuestionLanguage(_ language: String) -> Bool {
        language == "en" || language == "zh"
    }

    // Alternate stores get their own recording namespace as well as their own database.
    private static func isolatedAccount(for directory: URL) -> String {
        let path = directory.standardizedFileURL.path
        return "personal-practice-\(PersonalPracticeLibrary.digest(Data(path.utf8)))"
    }

    private struct HistoryExport: Encodable {
        let schemaVersion = 1
        let sourceCommit: String
        let questionLanguage: String
        let records: [PersonalPracticeRecord]
    }
}
