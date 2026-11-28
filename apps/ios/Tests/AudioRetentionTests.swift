import XCTest
import CryptoKit
@testable import LanguageLearning

final class AudioRetentionTests:XCTestCase {
    @MainActor func testPersonalRecordingsStayInTheirOwnAccountAndRejectPaths() throws {
        let personal="personal-audio-test-"+UUID().uuidString
        let other="connected-audio-test-"+UUID().uuidString
        let base=try FileManager.default.url(for:.applicationSupportDirectory,in:.userDomainMask,appropriateFor:nil,create:true).appendingPathComponent("Recordings")
        func directory(_ account:String) -> URL {
            base.appendingPathComponent(SHA256.hash(data:Data(account.utf8)).map { String(format:"%02x",$0) }.joined())
        }
        let audio=AudioCoordinator(),filename=UUID().uuidString+".m4a"
        for account in [personal,other] {
            try FileManager.default.createDirectory(at:directory(account),withIntermediateDirectories:true)
            try Data("test recording".utf8).write(to:directory(account).appendingPathComponent(filename))
        }
        defer { try? audio.erasePersonalRecordings(personal);try? audio.erasePersonalRecordings(other) }
        XCTAssertNotNil(audio.personalRecordingURL(filename:filename,account:personal))
        XCTAssertNil(audio.personalRecordingURL(filename:"../"+filename,account:personal))
        XCTAssertNil(audio.personalRecordingURL(filename:directory(other).appendingPathComponent(filename).path,account:personal))
        try audio.erasePersonalRecordings(personal)
        XCTAssertNil(audio.personalRecordingURL(filename:filename,account:personal))
        XCTAssertNotNil(audio.personalRecordingURL(filename:filename,account:other))
    }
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
