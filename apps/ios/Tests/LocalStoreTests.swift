import XCTest
@testable import LanguageLearning

final class LocalStoreTests:XCTestCase {
    var directory:URL!
    override func setUpWithError() throws { directory=FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString) }
    override func tearDownWithError() throws { try? FileManager.default.removeItem(at:directory) }
    func testRestartPreservesDraftAndOutbox() throws {
        let first=try LocalStore(directory:directory);first.useAccount("A")
        try first.saveDraft(id:"draft",text:"Unsent text")
        _=try first.enqueue(method:"POST",path:"/v1/attempts/a/answers",body:.object(["answers":.array([.number(1),.null,.number(0)])]),id:"operation")
        let restarted=try LocalStore(directory:directory);restarted.useAccount("A")
        XCTAssertEqual(try restarted.draft(id:"draft"),"Unsent text")
        XCTAssertEqual(try restarted.pending().map(\.id),["operation"])
        try restarted.acknowledge("operation",result:.object(["state":.string("completed")]))
        XCTAssertTrue(try restarted.pending().isEmpty)
        XCTAssertNotNil(try restarted.get(JSON.self,for:"ack:operation"))
    }
    func testAccountSwitchCannotReadOrReplayAnotherLearner() throws {
        let store=try LocalStore(directory:directory);store.useAccount("A")
        try store.put("Private A",for:"profile");try store.saveDraft(id:"d",text:"A submission")
        _=try store.enqueue(method:"PATCH",path:"/v1/preferences",body:.object(["enabled_modules":.array([])]),id:"same")
        store.useAccount("B")
        XCTAssertNil(try store.get(String.self,for:"profile"));XCTAssertEqual(try store.draft(id:"d"),"");XCTAssertTrue(try store.pending(includeBlocked:true).isEmpty)
        _=try store.enqueue(method:"PATCH",path:"/v1/preferences",body:.object([:]),id:"same")
        try store.erase();store.useAccount("A")
        XCTAssertEqual(try store.get(String.self,for:"profile"),"Private A");XCTAssertEqual(try store.pending().count,1)
    }
    func testIdempotencyPayloadConflict() throws {
        let store=try LocalStore(directory:directory)
        _=try store.enqueue(method:"POST",path:"/v1/attempts",body:.object([:]),id:"one")
        XCTAssertThrowsError(try store.enqueue(method:"POST",path:"/v1/attempts",body:.object(["different":.bool(true)]),id:"one"))
    }
    func testAssistanceAndQueuedRevealAreAtomicAndSurviveRestart() throws {
        let store=try LocalStore(directory:directory);store.useAccount("A")
        try store.stageAssistance(attempt:.object(["id":.string("attempt"),"assisted":.bool(false)]),cacheKey:"item",attemptID:"attempt",revision:0)
        let restarted=try LocalStore(directory:directory);restarted.useAccount("A")
        XCTAssertEqual(try restarted.get(JSON.self,for:"item")?["assisted"].bool,true)
        XCTAssertEqual(try restarted.pending().first?.id,"assist-attempt")
    }
    func testCacheEvictionPreservesDraftsAndPendingWork() throws {
        let store=try LocalStore(directory:directory)
        try store.saveDraft(id:"d",text:"draft");_=try store.enqueue(method:"POST",path:"/v1/test",body:.object([:]))
        try store.clearDownloads()
        XCTAssertEqual(try store.draft(id:"d"),"draft");XCTAssertEqual(try store.pending().count,1)
    }
}
