import CryptoKit
import Foundation

enum PersonalPracticeError: LocalizedError {
    case catalogUnavailable
    case invalidCatalog
    case entryUnavailable
    case contentChanged
    case audioUnavailable
    case audioIntegrity
    case answerRequired
    case responseRequired
    case invalidQuestionLanguage
    case invalidHistory
    case conflictingCompletion

    var errorDescription: String? {
        switch self {
        case .catalogUnavailable: "The built-in practice library could not be opened."
        case .invalidCatalog: "This version of the built-in practice library could not be read."
        case .entryUnavailable: "This lesson is unavailable for personal practice."
        case .contentChanged: "This lesson has been updated. Open it again from the library."
        case .audioUnavailable: "The built-in listening audio is unavailable."
        case .audioIntegrity: "The built-in listening audio could not be verified."
        case .answerRequired: "Choose one of the answers."
        case .responseRequired: "Try a response before opening the reference."
        case .invalidQuestionLanguage: "Choose English or Chinese for practice questions."
        case .invalidHistory: "Saved personal practice data could not be read. You can erase it in personal practice settings."
        case .conflictingCompletion: "This practice attempt already has a different result."
        }
    }
}

enum PersonalPracticePresentation {
    static func localized(_ value: JSON, language: String) -> String {
        value[language].string ?? value["en"].string ?? value["zh"].string ?? value.string ?? ""
    }

    static func cacheKey(entry: JSON, skill: Skill) -> String {
        cacheKey(entryID: entry["id"].string ?? "", skill: skill, checksum: entry[skill.rawValue]["content_sha256"].string ?? "")
    }

    fileprivate static func cacheKey(entryID: String, skill: Skill, checksum: String) -> String {
        "personal-practice:\(entryID):\(skill.rawValue):\(checksum)"
    }
}

struct PersonalPracticeLibrary {
    let entries: [JSON]
    let availableEntries: [JSON]
    let sourceCommit: String
    let notice: String
    private let entriesByID: [String: JSON]
    private let audioDirectory: URL

    init(bundle: Bundle = .main) throws {
        guard let catalogURL = bundle.url(forResource: "catalog", withExtension: "json", subdirectory: "PersonalStarter"),
              let resources = bundle.resourceURL else {
            throw PersonalPracticeError.catalogUnavailable
        }
        try self.init(catalogURL: catalogURL, audioDirectory: resources.appendingPathComponent("audio", isDirectory: true))
    }

    init(catalogURL: URL, audioDirectory: URL) throws {
        guard let data = try? Data(contentsOf: catalogURL) else { throw PersonalPracticeError.catalogUnavailable }
        guard let catalog = try? JSONDecoder().decode(JSON.self, from: data),
              catalog["schema_version"] == .number(1),
              let sourceCommit = catalog["source_commit"].string, Self.isHex(sourceCommit, length: 40),
              let notice = catalog["notice"].string, !notice.isEmpty,
              case .array(let entries) = catalog["entries"], !entries.isEmpty else {
            throw PersonalPracticeError.invalidCatalog
        }

        var byID: [String: JSON] = [:]
        var moduleIDs = Set<String>()
        for entry in entries {
            guard let id = entry["id"].string, Self.isIdentifier(id), byID[id] == nil,
                  Self.hasIdentifier(entry["sense_id"]), entry["quarantined"].bool != nil,
                  ["form", "pinyin", "meaning", "review_status"].allSatisfy({ Self.hasText(entry[$0]) }) else {
                throw PersonalPracticeError.invalidCatalog
            }
            for kind in ["introduction"] + Skill.allCases.map(\.rawValue) {
                let module = entry[kind]
                guard let moduleID = module["id"].string, Self.isIdentifier(moduleID), moduleIDs.insert(moduleID).inserted,
                      case .number(let revision) = module["revision"], let number = Int(exactly: revision), number > 0,
                      Self.hasIdentifier(module["family_id"]), Self.isLocalized(module["instructions"]),
                      let text = module["text"].string, !text.isEmpty,
                      let checksum = module["content_sha256"].string, Self.isHex(checksum, length: 64),
                      Self.validPayload(module["payload"], kind: kind) else {
                    throw PersonalPracticeError.invalidCatalog
                }
                if kind == "listening" {
                    guard module["audio_file"].string == "audio/\(id).mp3",
                          let checksum = module["audio_sha256"].string, Self.isHex(checksum, length: 64),
                          module["audio_script_sha256"].string == Self.digest(Data(text.utf8)) else {
                        throw PersonalPracticeError.invalidCatalog
                    }
                }
            }
            byID[id] = entry
        }
        self.entries = entries
        self.availableEntries = entries.filter { $0["quarantined"].bool == false }
        self.sourceCommit = sourceCommit
        self.notice = notice
        self.entriesByID = byID
        self.audioDirectory = audioDirectory.standardizedFileURL.resolvingSymlinksInPath()
    }

    func entry(id: String) throws -> JSON {
        guard let entry = entriesByID[id], entry["quarantined"].bool == false else {
            throw PersonalPracticeError.entryUnavailable
        }
        return entry
    }

    func currentEntry(_ entry: JSON, skill: Skill) throws -> JSON {
        guard let id = entry["id"].string else { throw PersonalPracticeError.entryUnavailable }
        let current = try self.entry(id: id)
        guard entry[skill.rawValue]["content_sha256"] == current[skill.rawValue]["content_sha256"] else {
            throw PersonalPracticeError.contentChanged
        }
        return current
    }

    func audioURL(entry: JSON) throws -> URL {
        let current = try currentEntry(entry, skill: .listening)
        guard let id = current["id"].string else { throw PersonalPracticeError.entryUnavailable }
        let url = audioDirectory.appendingPathComponent("\(id).mp3").resolvingSymlinksInPath()
        guard url.deletingLastPathComponent().path == audioDirectory.path,
              (try? url.resourceValues(forKeys: [.isRegularFileKey]).isRegularFile) == true,
              let data = try? Data(contentsOf: url), !data.isEmpty else {
            throw PersonalPracticeError.audioUnavailable
        }
        guard Self.digest(data) == current["listening"]["audio_sha256"].string else {
            throw PersonalPracticeError.audioIntegrity
        }
        return url
    }

    func check(entry: JSON, skill: Skill, answer: Int?, text: String, recorded: Bool) throws -> JSON {
        let module = try currentEntry(entry, skill: skill)[skill.rawValue]
        let payload = module["payload"]
        var result: [String: JSON] = ["skill": .string(skill.rawValue), "mastery_credit": .bool(false)]
        switch skill {
        case .listening, .reading:
            guard let question = payload["questions"].array.first else { throw PersonalPracticeError.invalidCatalog }
            let options = question["options"].array
            guard let answer, options.indices.contains(answer) else { throw PersonalPracticeError.answerRequired }
            guard let correct = options.firstIndex(where: { $0["id"] == question["answer"] }) else {
                throw PersonalPracticeError.invalidCatalog
            }
            result["correct"] = .bool(answer == correct)
            result["answer"] = .number(Double(correct))
            result["explanation"] = question["explanation"]
            result["transcript"] = module["text"]
        case .speaking, .writing:
            guard !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || (skill == .speaking && recorded) else {
                throw PersonalPracticeError.responseRequired
            }
            result["assessment"] = .string("self_review")
            result["reference"] = payload
        }
        return .object(result)
    }

    private static func hasText(_ value: JSON) -> Bool {
        value.string?.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty == false
    }

    private static func isLocalized(_ value: JSON) -> Bool {
        hasText(value["en"]) && hasText(value["zh"])
    }

    private static func hasIdentifier(_ value: JSON) -> Bool {
        guard let id = value.string else { return false }
        return isIdentifier(id)
    }

    fileprivate static func isIdentifier(_ value: String) -> Bool {
        func isAlphanumeric(_ byte: UInt8) -> Bool {
            (48...57).contains(byte) || (65...90).contains(byte) || (97...122).contains(byte)
        }
        guard value.utf8.count <= 128, let first = value.utf8.first, isAlphanumeric(first) else { return false }
        return value.utf8.dropFirst().allSatisfy { isAlphanumeric($0) || $0 == 45 || $0 == 95 }
    }

    fileprivate static func isHex(_ value: String, length: Int) -> Bool {
        value.utf8.count == length && value.utf8.allSatisfy { (48...57).contains($0) || (97...102).contains($0) }
    }

    static func digest(_ bytes: Data) -> String {
        SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
    }

    private static func validPayload(_ payload: JSON, kind: String) -> Bool {
        switch kind {
        case "introduction":
            isLocalized(payload["example"]) && hasText(payload["example"]["pinyin"]) && hasText(payload["explanation_en"])
        case "listening", "reading":
            validQuestion(payload["questions"])
        case "speaking":
            ["scenario", "goal", "opening", "example_response"].allSatisfy { isLocalized(payload[$0]) }
        case "writing":
            isLocalized(payload["task"]) && isLocalized(payload["expectations"]) && hasText(payload["reference_response"])
        default:
            false
        }
    }

    private static func validQuestion(_ value: JSON) -> Bool {
        guard case .array(let questions) = value, questions.count == 1, let question = questions.first,
              hasIdentifier(question["id"]), isLocalized(question["prompt"]), isLocalized(question["explanation"]),
              case .array(let options) = question["options"], options.count >= 2,
              let answer = question["answer"].string else { return false }
        var ids = Set<String>()
        for option in options {
            guard let id = option["id"].string, isIdentifier(id), ids.insert(id).inserted, isLocalized(option["text"]) else { return false }
        }
        return ids.contains(answer)
    }
}

struct PersonalPracticeRecord: Codable, Equatable {
    let entryID: String
    let skill: Skill
    let contentSHA256: String
    let completedCount: Int
    let lastPracticedAt: Date
    let dueAt: Date
    let needsReview: Bool
    let comfortableStreak: Int

    // Transport converts snake case back to entryId/contentSha256 during decoding.
    private enum CodingKeys: String, CodingKey {
        case entryID = "entryId"
        case contentSHA256 = "contentSha256"
        case skill, completedCount, lastPracticedAt, dueAt, needsReview, comfortableStreak
    }
}

/// A practice schedule based on the learner's result for each exact lesson revision.
struct PersonalPracticeProgress: Codable {
    struct Completion: Codable {
        let key: String
        let needsReview: Bool
        let practicedAt: Date
    }

    private static let comfortableIntervals = [1, 3, 7, 14]
    private var schemaVersion = 1
    private(set) var records: [String: PersonalPracticeRecord] = [:]
    private(set) var completions: [UUID: Completion] = [:]

    func validate() throws {
        guard schemaVersion == 1 else { throw PersonalPracticeError.invalidHistory }
        var counts: [String: Int] = [:]
        for completion in completions.values {
            guard let record = records[completion.key], completion.practicedAt <= record.lastPracticedAt else {
                throw PersonalPracticeError.invalidHistory
            }
            counts[completion.key, default: 0] += 1
        }
        for (key, record) in records {
            guard PersonalPracticeLibrary.isIdentifier(record.entryID),
                  PersonalPracticeLibrary.isHex(record.contentSHA256, length: 64),
                  key == PersonalPracticePresentation.cacheKey(entryID: record.entryID, skill: record.skill, checksum: record.contentSHA256),
                  record.completedCount == counts[key], record.lastPracticedAt < record.dueAt,
                  (0...Self.comfortableIntervals.count).contains(record.comfortableStreak),
                  record.needsReview == (record.comfortableStreak == 0) else {
                throw PersonalPracticeError.invalidHistory
            }
        }
    }

    mutating func record(entry: JSON, skill: Skill, needsReview: Bool, now: Date, operationID: UUID, calendar: Calendar = .current) throws -> Bool {
        guard let id = entry["id"].string, let hash = entry[skill.rawValue]["content_sha256"].string else {
            throw PersonalPracticeError.invalidCatalog
        }
        let key = PersonalPracticePresentation.cacheKey(entry: entry, skill: skill)
        if let completed = completions[operationID] {
            guard completed.key == key, completed.needsReview == needsReview else {
                throw PersonalPracticeError.conflictingCompletion
            }
            return false
        }

        let previous = records[key]
        let practicedAt = max(now, previous?.lastPracticedAt ?? now)
        let streak: Int
        let dueAt: Date
        if let previous, !needsReview, !previous.needsReview, previous.dueAt > practicedAt,
           calendar.isDate(previous.lastPracticedAt, inSameDayAs: practicedAt) {
            streak = previous.comfortableStreak
            dueAt = previous.dueAt
        } else {
            streak = needsReview ? 0 : min((previous?.comfortableStreak ?? 0) + 1, Self.comfortableIntervals.count)
            let days = needsReview ? 1 : Self.comfortableIntervals[streak - 1]
            dueAt = calendar.date(byAdding: .day, value: days, to: practicedAt) ?? practicedAt.addingTimeInterval(Double(days) * 86_400)
        }
        records[key] = PersonalPracticeRecord(
            entryID: id, skill: skill, contentSHA256: hash, completedCount: (previous?.completedCount ?? 0) + 1,
            lastPracticedAt: practicedAt, dueAt: dueAt, needsReview: needsReview, comfortableStreak: streak
        )
        completions[operationID] = Completion(key: key, needsReview: needsReview, practicedAt: practicedAt)
        return true
    }

    func completedToday(now: Date, calendar: Calendar = .current) -> Int {
        completions.values.filter { calendar.isDate($0.practicedAt, inSameDayAs: now) }.count
    }
}
