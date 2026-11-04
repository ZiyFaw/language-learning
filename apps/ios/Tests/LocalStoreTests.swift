import XCTest
import CryptoKit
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
    func testReservedActivationFreezesLanguageAndPrecedesOfflineAnswers() throws {
        let store=try LocalStore(directory:directory);store.useAccount("A")
        let reserved:JSON = .object(["id":.string("reserved"),"state":.string("reserved"),"revision":.number(0)])
        let activated=try store.stageActivation(attempt:reserved,cacheKey:"item",questions:.array([]),language:"zh",preferenceRevision:7)
        XCTAssertEqual(activated["revision"].int,1)
        _=try store.enqueue(method:"POST",path:"/v1/attempts/reserved/answers",body:.object(["expected_revision":.number(1),"answers":.array([.number(0),.number(0),.number(0)])]),id:"answer-reserved")
        try store.put("en",for:"next-question-language")
        XCTAssertEqual(try store.get(JSON.self,for:"item")?["question_language"].string,"zh")
        XCTAssertEqual(try store.pending().map(\.id),["activate-reserved","answer-reserved"])
    }
    @MainActor func testColdStartHydratesCatalogAndProgressBeforeNetwork() throws {
        let store=try LocalStore(directory:directory);store.useAccount("A")
        let entry=Lexeme(id:"lexeme",language:"x-structural",form:"fixture",alternateForms:[],pronunciations:[],senses:[.init(id:"sense",meaning:"fixture",usagePatterns:[],common:true)],frequency:[],classifications:[])
        try store.put([entry],for:"/v1/catalog")
        try store.put(JSON.object(["skills":.array([.object(["sense_id":.string("sense")])])]),for:"/v1/progress")
        try store.put(JSON.object(["state":.string("ready")]),for:"/v1/study-plans")
        let model=AppModel(local:store)
        XCTAssertEqual(model.catalog.first?.id,"lexeme")
        XCTAssertEqual(model.progress["skills"].array.count,1)
        XCTAssertEqual(model.plan["state"].string,"ready")
    }

    func testCorruptedCachedAudioIsEvictedWithoutLosingDrafts() throws {
        let store=try LocalStore(directory:directory)
        let content=Data("audio fixture".utf8)
        let digest=SHA256.hash(data:content).map { String(format:"%02x",$0) }.joined()
        let url=try store.storeMedia(key:"fixture",data:content,expectedChecksum:digest)
        try store.saveDraft(id:"d",text:"Keep this")
        try Data("corrupt".utf8).write(to:url)
        XCTAssertNil(try store.mediaURL(key:"fixture"))
        XCTAssertEqual(try store.draft(id:"d"),"Keep this")
    }

}
