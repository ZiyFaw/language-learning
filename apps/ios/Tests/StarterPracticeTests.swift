#if DEBUG
import XCTest
@testable import LanguageLearning

final class StarterPracticeTests:XCTestCase {
    func testHashIdentitySeparatesResultsWithoutChangingLegacyDraftKeys() {
        let legacy:JSON = .object(["id":.string("e000601"),"reading":.object(["id":.string("read-601"),"revision":.number(1)])])
        XCTAssertEqual(StarterPresentation.cacheKey(entry:legacy,skill:.reading),"starter:e000601:read-601:1")
        func entry(_ hash:String) -> JSON {
            .object(["id":.string("e000601"),"reading":.object(["id":.string("read-601"),"revision":.number(1),"content_sha256":.string(hash)])])
        }
        XCTAssertNotEqual(StarterPresentation.cacheKey(entry:entry(String(repeating:"a",count:64)),skill:.reading),StarterPresentation.cacheKey(entry:entry(String(repeating:"b",count:64)),skill:.reading))
    }
    func testMediaPathAcceptsSafeIDsBeyondTheFirstPack() throws {
        XCTAssertEqual(try StarterPresentation.path("e000601"),"/v1/dev/starter/e000601")
        XCTAssertEqual(try StarterPresentation.path("e000650"),"/v1/dev/starter/e000650")
        XCTAssertEqual(try StarterPresentation.path("e000651"),"/v1/dev/starter/e000651")
        for invalid in ["e00060","e0006501","../e000601","e000601?x=1","e０００６０１"] {
            XCTAssertThrowsError(try StarterPresentation.path(invalid))
        }
    }
    func testRevisedExerciseCannotRestoreOldReferenceOrDraft() throws {
        let first:JSON = .object(["id":.string("e000601"),"writing":.object(["id":.string("writing-601"),"revision":.number(1)])])
        let revised:JSON = .object(["id":.string("e000601"),"writing":.object(["id":.string("writing-601"),"revision":.number(2)])])
        let root=FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at:root) }
        let store=try LocalStore(directory:root);store.useAccount("starter-test-one")
        let originalKey=StarterPresentation.cacheKey(entry:first,skill:.writing)
        let revisedKey=StarterPresentation.cacheKey(entry:revised,skill:.writing)
        try store.saveDraft(id:originalKey,text:"My response")
        try store.put(JSON.object(["reference":.string("Old example")]),for:originalKey+":result")
        XCTAssertEqual(try store.draft(id:revisedKey),"")
        XCTAssertNil(try store.get(JSON.self,for:revisedKey+":result"))
        store.useAccount("starter-test-two")
        XCTAssertEqual(try store.draft(id:originalKey),"")
        XCTAssertNil(try store.get(JSON.self,for:originalKey+":result"))
    }
}
#endif
