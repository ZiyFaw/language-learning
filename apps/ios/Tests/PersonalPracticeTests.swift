import Foundation
import XCTest
@testable import LanguageLearning

final class PersonalPracticeTests: XCTestCase {
    private let now = Date(timeIntervalSince1970: 1_760_000_000)

    func testCatalogKeepsQuarantineOutsidePracticeAndAcceptsNewIDs() throws {
        let fixture = try makeFixture()
        let library = try fixture.library()
        XCTAssertEqual(library.entries.count, 4)
        XCTAssertEqual(library.availableEntries.compactMap { $0["id"].string }, ["e700000", "e800000", "e900000"])
        XCTAssertEqual(try library.entry(id: "e700000")["form"].string, "联系")
        XCTAssertThrowsError(try library.entry(id: "e950000"))
        XCTAssertThrowsError(try library.entry(id: "../e700000"))
        XCTAssertThrowsError(try library.entry(id: "e999999"))
    }

    func testCatalogRejectsInvalidIDsDuplicateEntriesAndBadAnswerKeys() throws {
        let fixture = try makeFixture()
        for entries in [
            [fixture.entry(id: "../bad")],
            [fixture.entry(id: "e700000"), fixture.entry(id: "e700000")],
            [fixture.entry(id: "e700000", answer: "C")],
            [fixture.entry(id: "e700000", secondOptionID: "A")],
            [fixture.entry(id: "e700000", audioScriptHash: String(repeating: "0", count: 64))],
            [fixture.entry(id: "e700000", moduleRevision: 1.5)]
        ] {
            try fixture.writeCatalog(entries)
            XCTAssertThrowsError(try fixture.library()) { error in
                XCTAssertEqual(error as? PersonalPracticeError, .invalidCatalog)
            }
        }
    }

    func testAudioChecksumAndDirectoryBoundaryAreCheckedBeforePlayback() throws {
        let fixture = try makeFixture()
        let library = try fixture.library()
        let entry = try library.entry(id: "e700000")
        let file = fixture.audioDirectory.appendingPathComponent("e700000.mp3")
        XCTAssertEqual(try library.audioURL(entry: entry).path, file.resolvingSymlinksInPath().path)
        try Data("different bytes".utf8).write(to: file)
        XCTAssertThrowsError(try library.audioURL(entry: entry)) { error in
            XCTAssertEqual(error as? PersonalPracticeError, .audioIntegrity)
        }
        try FileManager.default.removeItem(at: file)
        XCTAssertThrowsError(try library.audioURL(entry: entry)) { error in
            XCTAssertEqual(error as? PersonalPracticeError, .audioUnavailable)
        }
        let outside = fixture.root.appendingPathComponent("outside.mp3")
        try fixture.audioBytes.write(to: outside)
        try FileManager.default.createSymbolicLink(at: file, withDestinationURL: outside)
        XCTAssertThrowsError(try library.audioURL(entry: entry))
    }

    @MainActor func testChecksAreLocalAndProductiveReferencesRequireSelfRatingForHistory() throws {
        let fixture = try makeFixture()
        let model = try fixture.model()
        let entry = try model.entry(id: "e700000")
        let wrong = try model.check(entry: entry, skill: .listening, answer: 0)
        let correct = try model.check(entry: entry, skill: .reading, answer: 1)
        XCTAssertEqual(wrong["correct"].bool, false)
        XCTAssertEqual(wrong["transcript"].string, "今天联系老师。")
        XCTAssertEqual(correct["correct"].bool, true)
        XCTAssertEqual(correct["answer"].int, 1)
        XCTAssertEqual(correct["mastery_credit"].bool, false)
        XCTAssertThrowsError(try model.check(entry: entry, skill: .reading, answer: -1))
        XCTAssertThrowsError(try model.check(entry: entry, skill: .writing, text: " \n ", recorded: true))
        XCTAssertThrowsError(try model.check(entry: entry, skill: .speaking))
        let speaking = try model.check(entry: entry, skill: .speaking, recorded: true)
        XCTAssertEqual(speaking["assessment"].string, "self_review")
        XCTAssertEqual(speaking["reference"]["example_response"]["zh"].string, "联系老师")
        let writing = try model.check(entry: entry, skill: .writing, text: "联系老师")
        XCTAssertEqual(writing["reference"]["reference_response"].string, "今天联系老师。")
        XCTAssertNil(writing["correct"].bool)
        XCTAssertTrue(model.history.isEmpty)

        try model.recordPractice(entry: entry, skill: .speaking, needsReview: true, now: now)
        XCTAssertEqual(model.record(for: entry, skill: .speaking)?.needsReview, true)
        XCTAssertEqual(model.record(for: entry, skill: .speaking)?.completedCount, 1)
        XCTAssertNil(model.record(for: entry, skill: .writing))
        XCTAssertTrue(try model.local.pending(includeBlocked: true).isEmpty)
    }

    @MainActor func testHistoryAndSettingsPersistAcrossRelaunchWithIdempotentRetries() throws {
        let fixture = try makeFixture()
        let first = try fixture.model()
        let entry = try first.entry(id: "e700000")
        let operation = UUID()
        try first.recordPractice(entry: entry, skill: .reading, needsReview: false, now: now, operationID: operation)
        try first.setQuestionLanguage("zh")
        XCTAssertThrowsError(try first.setQuestionLanguage("other"))

        let reopened = try fixture.model()
        XCTAssertNil(reopened.storageError)
        XCTAssertEqual(reopened.history, first.history)
        XCTAssertEqual(reopened.questionLanguage, "zh")
        XCTAssertEqual(reopened.completedToday(now: now), 1)
        XCTAssertEqual(first.account, reopened.account)
        try reopened.recordPractice(entry: entry, skill: .reading, needsReview: false, now: now.addingTimeInterval(200_000), operationID: operation)
        XCTAssertEqual(reopened.history, first.history)
        XCTAssertThrowsError(try reopened.recordPractice(entry: entry, skill: .reading, needsReview: true, now: now, operationID: operation))

        try reopened.local.saveDraft(id: "private-draft", text: "Private learner response")
        let export = try JSONDecoder().decode(JSON.self, from: reopened.exportHistory())
        XCTAssertEqual(export["question_language"].string, "zh")
        XCTAssertEqual(export["records"].array.first?["entry_id"].string, "e700000")
        XCTAssertFalse(String(decoding: try reopened.exportHistory(), as: UTF8.self).contains("Private learner response"))
    }

    @MainActor func testReviewDatesAndDueOrderUseTheCurrentExactModule() throws {
        let fixture = try makeFixture()
        let model = try fixture.model()
        let first = try model.entry(id: "e700000")
        let second = try model.entry(id: "e800000")
        let third = try model.entry(id: "e900000")
        let yesterday = try XCTUnwrap(Calendar.current.date(byAdding: .day, value: -1, to: now))
        try model.recordPractice(entry: second, skill: .writing, needsReview: true, now: yesterday)
        try model.recordPractice(entry: first, skill: .reading, needsReview: false, now: now)
        try model.recordPractice(entry: first, skill: .listening, needsReview: true, now: now)
        try model.recordPractice(entry: third, skill: .reading, needsReview: false, now: now)
        let tomorrow = try XCTUnwrap(Calendar.current.date(byAdding: .day, value: 1, to: now))
        XCTAssertEqual(model.dueEntries(now: yesterday), [])
        XCTAssertEqual(model.dueEntries(now: now), [second])
        XCTAssertEqual(model.dueEntries(now: tomorrow), [second, first, third])
        XCTAssertEqual(model.dueSkills(for: first, now: tomorrow), [.listening, .reading])
        XCTAssertEqual(model.completedToday(now: now), 3)

        try model.recordPractice(entry: first, skill: .reading, needsReview: false, now: tomorrow)
        let threeDaysLater = try XCTUnwrap(Calendar.current.date(byAdding: .day, value: 3, to: tomorrow))
        XCTAssertEqual(model.record(for: first, skill: .reading)?.dueAt, threeDaysLater)
        try model.recordPractice(entry: first, skill: .reading, needsReview: true, now: threeDaysLater)
        XCTAssertEqual(model.record(for: first, skill: .reading)?.comfortableStreak, 0)

        let revised = fixture.entry(id: "e700000", revisedReading: true)
        try fixture.writeCatalog([revised, second, third])
        let reopened = try fixture.model()
        XCTAssertEqual(first["reading"]["revision"], revised["reading"]["revision"])
        XCTAssertNotEqual(PersonalPracticePresentation.cacheKey(entry: first, skill: .reading), PersonalPracticePresentation.cacheKey(entry: revised, skill: .reading))
        XCTAssertNil(reopened.record(for: revised, skill: .reading))
        XCTAssertEqual(reopened.record(for: revised, skill: .listening)?.completedCount, 1)
        XCTAssertThrowsError(try reopened.check(entry: first, skill: .reading, answer: 1))
        XCTAssertEqual(reopened.history[PersonalPracticePresentation.cacheKey(entry: first, skill: .reading)]?.completedCount, 3)
    }

    @MainActor func testResetRecoversCorruptSavedHistoryAndPreservesSeparatePracticeData() throws {
        let fixture = try makeFixture()
        var erasedAccounts: [String] = []
        let model = try fixture.model()
        let other = try fixture.model(storageName: "another-store")
        let entry = try model.entry(id: "e700000")
        XCTAssertNotEqual(model.account, "personal-practice")
        XCTAssertNotEqual(model.account, other.account)
        try other.recordPractice(entry: entry, skill: .listening, needsReview: false, now: now)
        try model.local.put("unreadable", for: "personal-practice-progress-v1")
        try model.local.saveDraft(id: "draft", text: "Text to erase")
        let damaged = try fixture.model { erasedAccounts.append($0) }
        XCTAssertNotNil(damaged.storageError)
        XCTAssertThrowsError(try damaged.recordPractice(entry: entry, skill: .reading, needsReview: true, now: now))
        XCTAssertThrowsError(try damaged.exportHistory())
        XCTAssertEqual(try damaged.local.get(String.self, for: "personal-practice-progress-v1"), "unreadable")

        try damaged.reset()
        XCTAssertEqual(erasedAccounts, [model.account])
        XCTAssertNil(damaged.storageError)
        XCTAssertTrue(damaged.history.isEmpty)
        XCTAssertEqual(try damaged.local.draft(id: "draft"), "")
        XCTAssertNil(try damaged.local.get(String.self, for: "personal-practice-progress-v1"))
        XCTAssertEqual(try fixture.model(storageName: "another-store").record(for: entry, skill: .listening)?.completedCount, 1)
    }

    func testComfortableRepeatsOnTheSameDayKeepTheirReviewDate() throws {
        let fixture = try makeFixture()
        let entry = try fixture.library().entry(id: "e700000")
        let calendar = Calendar(identifier: .gregorian)
        let start = calendar.startOfDay(for: now)
        let repeatTime = start.addingTimeInterval(3_600)
        let key = PersonalPracticePresentation.cacheKey(entry: entry, skill: .reading)
        var progress = PersonalPracticeProgress()
        XCTAssertTrue(try progress.record(entry: entry, skill: .reading, needsReview: false, now: start, operationID: UUID(), calendar: calendar))
        let firstDue = try XCTUnwrap(progress.records[key]?.dueAt)
        XCTAssertTrue(try progress.record(entry: entry, skill: .reading, needsReview: false, now: repeatTime, operationID: UUID(), calendar: calendar))
        XCTAssertEqual(progress.records[key]?.completedCount, 2)
        XCTAssertEqual(progress.records[key]?.comfortableStreak, 1)
        XCTAssertEqual(progress.records[key]?.dueAt, firstDue)
        XCTAssertTrue(try progress.record(entry: entry, skill: .reading, needsReview: true, now: repeatTime, operationID: UUID(), calendar: calendar))
        XCTAssertEqual(progress.records[key]?.comfortableStreak, 0)
        XCTAssertEqual(progress.records[key]?.dueAt, calendar.date(byAdding: .day, value: 1, to: repeatTime))
    }

    private func makeFixture() throws -> Fixture {
        let fixture = Fixture(root: FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true))
        try FileManager.default.createDirectory(at: fixture.audioDirectory, withIntermediateDirectories: true)
        addTeardownBlock { try FileManager.default.removeItem(at: fixture.root) }
        let entries = [fixture.entry(id: "e700000"), fixture.entry(id: "e800000"), fixture.entry(id: "e900000"), fixture.entry(id: "e950000", quarantined: true)]
        try fixture.writeCatalog(entries)
        try fixture.audioBytes.write(to: fixture.audioDirectory.appendingPathComponent("e700000.mp3"))
        return fixture
    }

    private struct Fixture {
        let root: URL
        let audioBytes = Data("fixture audio for checksum tests".utf8)
        var audioDirectory: URL { root.appendingPathComponent("audio", isDirectory: true) }
        var catalogURL: URL { root.appendingPathComponent("catalog.json") }

        func library() throws -> PersonalPracticeLibrary {
            try PersonalPracticeLibrary(catalogURL: catalogURL, audioDirectory: audioDirectory)
        }

        @MainActor func model(storageName: String = "practice", removeRecordings: @escaping (String) throws -> Void = { _ in }) throws -> PersonalPracticeModel {
            try PersonalPracticeModel(catalogURL: catalogURL, audioDirectory: audioDirectory, directory: root.appendingPathComponent(storageName), removeRecordings: removeRecordings)
        }

        func writeCatalog(_ entries: [JSON]) throws {
            let catalog = JSON.object([
                "schema_version": .number(1), "source_commit": .string(String(repeating: "a", count: 40)),
                "notice": .string("Draft personal practice"), "entries": .array(entries)
            ])
            try JSONEncoder().encode(catalog).write(to: catalogURL, options: .atomic)
        }

        func entry(id: String, quarantined: Bool = false, answer: String = "B", secondOptionID: String = "B", audioScriptHash: String? = nil, moduleRevision: Double = 1, revisedReading: Bool = false) -> JSON {
            let script = "今天联系老师。"
            let bilingual: JSON = .object(["en": .string("Contact the teacher"), "zh": .string("联系老师")])
            let example: JSON = .object(bilingual.object.merging(["pinyin": .string("lian2 xi4 lao3 shi1")]) { _, right in right })
            let question = JSON.object([
                "id": .string("q1"), "prompt": bilingual, "explanation": bilingual, "answer": .string(answer),
                "options": .array([.object(["id": .string("A"), "text": bilingual]), .object(["id": .string(secondOptionID), "text": bilingual])])
            ])
            let receptive: JSON = .object(["scenario": bilingual, "questions": .array([question])])
            func module(_ kind: String, payload: JSON, extra: [String: JSON] = [:]) -> JSON {
                let version = (revisedReading && kind == "reading") ? "updated" : "first"
                let digest = PersonalPracticeLibrary.digest(Data("\(id):\(kind):\(version)".utf8))
                let fields: [String: JSON] = [
                    "id": .string("module-\(id)-\(kind)"), "revision": .number(moduleRevision), "family_id": .string("family-\(id)"),
                    "text": .string(script), "instructions": bilingual, "payload": payload, "content_sha256": .string(digest)
                ]
                return .object(fields.merging(extra) { _, right in right })
            }
            return .object([
                "id": .string(id), "form": .string("联系"), "pinyin": .string("lian2 xi4"), "meaning": .string("to contact"),
                "sense_id": .string("s700000"), "quarantined": .bool(quarantined), "review_status": .string("draft"),
                "introduction": module("introduction", payload: .object(["example": example, "explanation_en": .string("Contact a person.")])),
                "listening": module("listening", payload: receptive, extra: [
                    "audio_file": .string("audio/\(id).mp3"), "audio_sha256": .string(PersonalPracticeLibrary.digest(audioBytes)),
                    "audio_script_sha256": .string(audioScriptHash ?? PersonalPracticeLibrary.digest(Data(script.utf8)))
                ]),
                "reading": module("reading", payload: receptive),
                "speaking": module("speaking", payload: .object(["scenario": bilingual, "goal": bilingual, "opening": bilingual, "example_response": example])),
                "writing": module("writing", payload: .object(["task": bilingual, "expectations": bilingual, "reference_response": .string(script)]))
            ])
        }
    }
}
