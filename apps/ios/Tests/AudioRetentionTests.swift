import XCTest
@testable import LanguageLearning

final class AudioRetentionTests:XCTestCase {
    @MainActor func testUnsentRecordingSurvivesLaunchAndCanBeDeletedAfterRestore() throws {
        let root=try FileManager.default.url(for:.applicationSupportDirectory,in:.userDomainMask,appropriateFor:nil,create:true).appendingPathComponent("Recordings").appendingPathComponent("retention-test-"+UUID().uuidString)
        try FileManager.default.createDirectory(at:root,withIntermediateDirectories:true)
        defer { try? FileManager.default.removeItem(at:root) }
        let recording=root.appendingPathComponent("unsent.m4a")
        try Data("unsent test bytes".utf8).write(to:recording)
        try FileManager.default.setAttributes([.creationDate:Date().addingTimeInterval(-172800)],ofItemAtPath:recording.path)
        let audio=AudioCoordinator()
        XCTAssertTrue(FileManager.default.fileExists(atPath:recording.path),"Local unsent work has no uploaded-audio expiry")
        XCTAssertNil(audio.recordingURL,"Simulate a restored draft whose recorder is no longer in memory")
        audio.discardRecording(recording)
        XCTAssertFalse(FileManager.default.fileExists(atPath:recording.path))
    }
}
