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

    func testOfflineFirstAnswersRemainFrozenAfterRestartAndAcknowledgement() throws {
        let store=try LocalStore(directory:directory);store.useAccount("A")
        let active:JSON = .object(["id":.string("a"),"state":.string("active"),"revision":.number(1)])
        let first:JSON = .array([.number(0),.null,.number(1)])
        _=try store.enqueue(method:"POST",path:"/v1/attempts/a/answers",body:.object(["expected_revision":.number(1),"answers":first]),id:"answer-a")
        try store.put([2,2,2],for:"answers:a") // A stale editable draft is not submitted evidence.
        let restarted=try LocalStore(directory:directory);restarted.useAccount("A")
        let restored=try restarted.recoverAttempt(active)
        XCTAssertEqual(restored["answers"],first)
        XCTAssertEqual(restored["pending_submission"].bool,true)
        let receipt:JSON = .object(["id":.string("a"),"state":.string("completed"),"revision":.number(2),"answers":first])
        try restarted.acknowledge("answer-a",result:receipt)
        let acknowledged=try restarted.recoverAttempt(active)
        XCTAssertEqual(acknowledged["state"].string,"completed")
        XCTAssertEqual(acknowledged["pending_submission"].bool,false)
        let laterAssisted:JSON = .object(["id":.string("a"),"revision":.number(3),"assisted":.bool(true)])
        XCTAssertEqual(try restarted.recoverAttempt(laterAssisted)["assisted"].bool,true)
    }

    func testWritingDraftPlaceholderAndExactSubmissionCommitTogether() throws {
        let store=try LocalStore(directory:directory);store.useAccount("A")
        let original:JSON = .object(["cycle_id":.string("c"),"text":.string("First response"),"revision_of":.null])
        _=try store.stageWriting(draftID:"writing:c:first",text:"First response",body:original)
        let restarted=try LocalStore(directory:directory);restarted.useAccount("A")
        XCTAssertEqual(try restarted.draft(id:"writing:c:first"),"First response")
        XCTAssertEqual(try restarted.get(JSON.self,for:"submission:writing:c:first")?["state"].string,"pending_sync")
        XCTAssertEqual(try restarted.pending(includeBlocked:true).first?.body,original)
        let changed:JSON = .object(["cycle_id":.string("c"),"text":.string("Replacement"),"revision_of":.null])
        XCTAssertThrowsError(try restarted.stageWriting(draftID:"writing:c:first",text:"Replacement",body:changed))
        XCTAssertEqual(try restarted.draft(id:"writing:c:first"),"First response")
        XCTAssertEqual(try restarted.pending(includeBlocked:true).first?.body,original)
    }

    func testLostConversationCreationResponseRestoresReceiptAfterRelaunchAndFlush() throws {
        for mode in ["guided","free"] {
            let key="conversation:\(mode):\(mode)"
            let body:JSON = .object(["mode":.string(mode)])
            let store=try LocalStore(directory:directory);store.useAccount("A")
            let operation=try store.stageConversation(key:key,body:body)
            let restarted=try LocalStore(directory:directory);restarted.useAccount("A")
            XCTAssertEqual(try restarted.pending(includeBlocked:true).first(where:{$0.id==operation})?.body,body)
            XCTAssertTrue(try restarted.conversationCreationPending(key:key))
            XCTAssertNil(try restarted.restoreConversationCreation(key:key,interrupted:true))
            // Simulate a successful outbox flush after the original response was lost.
            let receipt:JSON = .object(["id":.string("server-"+mode),"state":.string("active"),"revision":.number(1)])
            try restarted.acknowledge(operation,result:receipt)
            let relaunched=try LocalStore(directory:directory);relaunched.useAccount("A")
            XCTAssertEqual(try relaunched.restoreConversationCreation(key:key,interrupted:true),receipt)
            XCTAssertEqual(try relaunched.get(JSON.self,for:key),receipt)
            XCTAssertEqual(try relaunched.get(Bool.self,for:"recovery:"+key),true)
            XCTAssertFalse(try relaunched.conversationCreationPending(key:key))
            XCTAssertTrue(try relaunched.pending(includeBlocked:true).isEmpty)
            XCTAssertNil(try relaunched.get(JSON.self,for:"ack:"+operation))
        }
    }

    func testConversationCreationReceiptCannotCrossAccounts() throws {
        let store=try LocalStore(directory:directory);store.useAccount("A")
        let key="conversation:free:free"
        let operation=try store.stageConversation(key:key,body:.object(["mode":.string("free")]))
        try store.acknowledge(operation,result:.object(["id":.string("private"),"state":.string("active")]))
        store.useAccount("B")
        XCTAssertFalse(try store.conversationCreationPending(key:key))
        XCTAssertNil(try store.restoreConversationCreation(key:key,interrupted:true))
        store.useAccount("A")
        XCTAssertEqual(try store.restoreConversationCreation(key:key,interrupted:true)?["id"].string,"private")
    }
    func testAbandoningFailedConversationCreationAllowsNewStart() throws {
        let store=try LocalStore(directory:directory);store.useAccount("A")
        let key="conversation:free:free"
        let operation=try store.stageConversation(key:key,body:.object(["mode":.string("free")]))
        try store.fail(operation,retryable:false,code:"rejected")
        try store.abandon(operation)
        XCTAssertFalse(try store.conversationCreationPending(key:key))
        XCTAssertNotEqual(try store.stageConversation(key:key,body:.object(["mode":.string("free")])),operation)
    }
    func testExpiredCreationReceiptWithIDRequiresAuthoritativeRecovery() throws {
        let store=try LocalStore(directory:directory);store.useAccount("A")
        let key="conversation:cycle:guided"
        let operation=try store.stageConversation(key:key,body:.object(["mode":.string("guided")]))
        let receipt:JSON = .object(["state":.string("receipt_expired"),"effect_already_committed":.bool(true),"id":.string("existing")])
        try store.acknowledge(operation,result:receipt)
        let restarted=try LocalStore(directory:directory);restarted.useAccount("A")
        XCTAssertEqual(try restarted.restoreConversationCreation(key:key,interrupted:false),receipt)
        XCTAssertEqual(try restarted.get(Bool.self,for:"recovery:"+key),true)
        XCTAssertFalse(try restarted.conversationCreationPending(key:key))
        XCTAssertFalse(try restarted.conversationCreationReceiptMissingID(key:key))
    }
    func testLegacyExpiredCreationCanBeForgottenAndNextActiveSessionRequiresRecovery() throws {
        let store=try LocalStore(directory:directory);store.useAccount("A")
        let key="conversation:cycle:guided"
        let operation=try store.stageConversation(key:key,body:.object(["mode":.string("guided")]))
        try store.acknowledge(operation,result:.object(["state":.string("receipt_expired"),"effect_already_committed":.bool(true)]))
        let restarted=try LocalStore(directory:directory);restarted.useAccount("A")
        XCTAssertNil(try restarted.restoreConversationCreation(key:key,interrupted:true))
        XCTAssertTrue(try restarted.conversationCreationReceiptMissingID(key:key))
        try restarted.forgetExpiredConversationCreation(key:key)
        XCTAssertFalse(try restarted.conversationCreationPending(key:key))
        XCTAssertTrue(try restarted.pending(includeBlocked:true).isEmpty)
        XCTAssertNil(try restarted.get(JSON.self,for:"ack:"+operation))
        let next=try restarted.stageConversation(key:key,body:.object(["mode":.string("guided")]))
        try restarted.acknowledge(next,result:.object(["id":.string("existing"),"state":.string("active")]))
        XCTAssertNotNil(try restarted.restoreConversationCreation(key:key,interrupted:false))
        XCTAssertEqual(try restarted.get(Bool.self,for:"recovery:"+key),true)
    }

}
