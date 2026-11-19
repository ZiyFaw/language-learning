import Foundation
import GRDB
import CryptoKit

/// SQLite is local durability, never canonical learning authority.
final class LocalStore: @unchecked Sendable {
    private let database: DatabaseQueue
    let directory: URL
    private(set) var account="signed-out"
    private var namespace:String { SHA256.hash(data:Data(account.utf8)).map { String(format:"%02x",$0) }.joined()+":" }
    private func scoped(_ key:String) -> String { namespace+key }
    func useAccount(_ account:String) { self.account=account }

    init(directory: URL? = nil, account: String? = nil) throws {
        let root = try directory ?? FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask, appropriateFor: nil, create: true).appendingPathComponent("LanguageLearning", isDirectory: true)
        self.directory = root
        try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true, attributes: [.protectionKey: FileProtectionType.completeUntilFirstUserAuthentication])
        database = try DatabaseQueue(path: root.appendingPathComponent("learning.sqlite").path)
        var migrator = DatabaseMigrator()
        migrator.registerMigration("v1") { db in
            try db.execute(sql: "CREATE TABLE cache (key TEXT PRIMARY KEY, payload BLOB NOT NULL, updated REAL NOT NULL)")
            try db.execute(sql: "CREATE TABLE drafts (id TEXT PRIMARY KEY, text TEXT NOT NULL, updated REAL NOT NULL)")
            try db.execute(sql: "CREATE TABLE outbox (id TEXT PRIMARY KEY, method TEXT NOT NULL, path TEXT NOT NULL, payload BLOB NOT NULL, created REAL NOT NULL, retry_at REAL NOT NULL, retries INTEGER NOT NULL DEFAULT 0, error TEXT, blocked INTEGER NOT NULL DEFAULT 0)")
            try db.execute(sql: "CREATE TABLE media (key TEXT PRIMARY KEY, filename TEXT NOT NULL, checksum TEXT NOT NULL, size INTEGER NOT NULL)")
        }
        migrator.registerMigration("v2-account-partition") { db in
            try db.execute(sql:"ALTER TABLE outbox ADD COLUMN owner TEXT NOT NULL DEFAULT 'quarantined-legacy'")
        }
        try migrator.migrate(database)
        self.account=account ?? Keychain.read()?.subject ?? "signed-out"
        var values = URLResourceValues(); values.isExcludedFromBackup = true
        var excluded = root; try excluded.setResourceValues(values)
    }
    func put<T: Encodable>(_ value: T, for key: String) throws {
        let bytes = try Transport.encoder.encode(value)
        try database.write { db in try db.execute(sql: "INSERT INTO cache VALUES (?,?,?) ON CONFLICT(key) DO UPDATE SET payload=excluded.payload,updated=excluded.updated", arguments: [scoped(key),bytes,Date().timeIntervalSince1970]) }
    }
    func get<T: Decodable>(_ type: T.Type, for key: String) throws -> T? {
        let bytes = try database.read { db in try Data.fetchOne(db, sql: "SELECT payload FROM cache WHERE key=?", arguments: [scoped(key)]) }
        return try bytes.map { try Transport.decoder.decode(type, from: $0) }
    }
    func saveDraft(id: String, text: String) throws {
        try database.write { db in try db.execute(sql: "INSERT INTO drafts VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET text=excluded.text,updated=excluded.updated", arguments: [scoped(id),text,Date().timeIntervalSince1970]) }
    }
    func draft(id: String) throws -> String {
        try database.read { db in try String.fetchOne(db, sql: "SELECT text FROM drafts WHERE id=?", arguments: [scoped(id)]) ?? "" }
    }
    func deleteDraft(id: String) throws { try database.write { db in try db.execute(sql: "DELETE FROM drafts WHERE id=?", arguments: [scoped(id)]) } }
    /// Persist before transmission; the same ID is used after uncertainty/restart.
    func enqueue(method: String, path: String, body: JSON, id: String = UUID().uuidString) throws -> String {
        let bytes=try Transport.encoder.encode(body)
        try database.write { db in
            if let row=try Row.fetchOne(db, sql:"SELECT method,path,payload FROM outbox WHERE id=?",arguments:[scoped(id)]) {
                let oldBytes: Data=row["payload"]; let oldMethod:String=row["method"]; let oldPath:String=row["path"]
                guard oldBytes == bytes, oldMethod == method, oldPath == path else { throw APIProblem(code:"idempotency_conflict",message:"This operation ID already has different content.",retryable:false,status:409) }
            } else { try db.execute(sql:"INSERT INTO outbox(id,method,path,payload,created,retry_at,owner) VALUES(?,?,?,?,?,?,?)",arguments:[scoped(id),method,path,bytes,Date().timeIntervalSince1970,0,account]) }
        }
        return id
    }
    func stageWriting(draftID:String,text:String,body:JSON) throws -> JSON {
        let path="/v1/writing-submissions"
        let placeholder:JSON = .object(["state":.string("pending_sync"),"operation_id":.string(draftID)])
        let payload=try Transport.encoder.encode(body),cached=try Transport.encoder.encode(placeholder)
        try database.write { db in
            if let row=try Row.fetchOne(db,sql:"SELECT method,path,payload FROM outbox WHERE id=?",arguments:[scoped(draftID)]) {
                let old:Data=row["payload"];let method:String=row["method"];let previousPath:String=row["path"]
                guard old==payload,method=="POST",previousPath==path else { throw APIProblem(code:"idempotency_conflict",message:"The first writing response is already preserved.",retryable:false,status:409) }
            } else {
                try db.execute(sql:"INSERT INTO outbox(id,method,path,payload,created,retry_at,owner) VALUES(?,?,?,?,?,?,?)",arguments:[scoped(draftID),"POST",path,payload,Date().timeIntervalSince1970,0,account])
            }
            try db.execute(sql:"INSERT INTO drafts VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET text=excluded.text,updated=excluded.updated",arguments:[scoped(draftID),text,Date().timeIntervalSince1970])
            try db.execute(sql:"INSERT INTO cache VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET payload=excluded.payload,updated=excluded.updated",arguments:[scoped("submission:"+draftID),cached,Date().timeIntervalSince1970])
        }
        return placeholder
    }
    /// A creation receipt must remain discoverable even if the response is lost and
    /// the outbox acknowledges it after the screen or process has gone away.
    func stageConversation(key:String,body:JSON) throws -> String {
        let marker=scoped("creation:"+key), payload=try Transport.encoder.encode(body)
        return try database.write { db in
            if let bytes=try Data.fetchOne(db,sql:"SELECT payload FROM cache WHERE key=?",arguments:[marker]) { return try Transport.decoder.decode(String.self,from:bytes) }
            let operation="conversation-create-"+UUID().uuidString
            let encoded=try Transport.encoder.encode(operation)
            try db.execute(sql:"INSERT INTO outbox(id,method,path,payload,created,retry_at,owner) VALUES(?,?,?,?,?,?,?)",arguments:[scoped(operation),"POST","/v1/conversations",payload,Date().timeIntervalSince1970,0,account])
            try db.execute(sql:"INSERT INTO cache VALUES(?,?,?)",arguments:[marker,encoded,Date().timeIntervalSince1970])
            return operation
        }
    }
    func conversationCreationPending(key:String) throws -> Bool { try get(String.self,for:"creation:"+key) != nil }
    func conversationCreationReceiptMissingID(key:String) throws -> Bool {
        guard let operation=try get(String.self,for:"creation:"+key),let receipt=try get(JSON.self,for:"ack:"+operation) else { return false }
        return receipt["state"].string == "receipt_expired" && receipt["id"].string == nil
    }
    /// Older expired receipts lack an ID. Explicitly forgetting one never replays it;
    /// a later guided start may find the old session and must still recover it.
    func forgetExpiredConversationCreation(key:String) throws {
        try database.write { db in
            let marker=scoped("creation:"+key)
            guard let data=try Data.fetchOne(db,sql:"SELECT payload FROM cache WHERE key=?",arguments:[marker]) else { return }
            let operation=try Transport.decoder.decode(String.self,from:data)
            let ack=scoped("ack:"+operation)
            guard let bytes=try Data.fetchOne(db,sql:"SELECT payload FROM cache WHERE key=?",arguments:[ack]) else { return }
            let receipt=try Transport.decoder.decode(JSON.self,from:bytes)
            guard receipt["state"].string == "receipt_expired",receipt["id"].string == nil else { return }
            let flag=try Transport.encoder.encode(true)
            try db.execute(sql:"INSERT INTO cache VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET payload=excluded.payload,updated=excluded.updated",arguments:[scoped("creation-recovery:"+key),flag,Date().timeIntervalSince1970])
            try db.execute(sql:"DELETE FROM cache WHERE key IN (?,?)",arguments:[marker,ack])
        }
    }
    /// Promote an acknowledged creation and its recovery marker in one transaction.
    func restoreConversationCreation(key:String,interrupted:Bool) throws -> JSON? {
        try database.write { db in
            let marker=scoped("creation:"+key)
            guard let operationBytes=try Data.fetchOne(db,sql:"SELECT payload FROM cache WHERE key=?",arguments:[marker]) else { return nil }
            let operation=try Transport.decoder.decode(String.self,from:operationBytes)
            guard let receipt=try Data.fetchOne(db,sql:"SELECT payload FROM cache WHERE key=?",arguments:[scoped("ack:"+operation)]) else { return nil }
            let conversation=try Transport.decoder.decode(JSON.self,from:receipt)
            if conversation["state"].string == "receipt_expired",conversation["id"].string == nil { return nil }
            guard conversation["id"].string != nil else { throw APIProblem(code:"invalid_creation_receipt",message:"The saved conversation could not be restored.",retryable:false,status:0) }
            let flagKey=scoped("creation-recovery:"+key)
            let flag=try Data.fetchOne(db,sql:"SELECT payload FROM cache WHERE key=?",arguments:[flagKey])
            let forced=try flag.map { try Transport.decoder.decode(Bool.self,from:$0) } ?? false
            let recovery=try Transport.encoder.encode(conversation["state"].string == "receipt_expired" || ((interrupted || forced) && conversation["state"].string == "active"))
            try db.execute(sql:"INSERT INTO cache VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET payload=excluded.payload,updated=excluded.updated",arguments:[scoped(key),receipt,Date().timeIntervalSince1970])
            try db.execute(sql:"INSERT INTO cache VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET payload=excluded.payload,updated=excluded.updated",arguments:[scoped("recovery:"+key),recovery,Date().timeIntervalSince1970])
            try db.execute(sql:"DELETE FROM cache WHERE key IN (?,?,?)",arguments:[marker,scoped("ack:"+operation),flagKey])
            return conversation
        }
    }
    func stageAssistance(attempt:JSON,cacheKey:String,attemptID:String,revision:Int) throws {
        var marked=attempt.object;marked["assisted"] = .bool(true)
        let payload=try Transport.encoder.encode(JSON.object(["expected_revision":.number(Double(revision))]))
        let cached=try Transport.encoder.encode(JSON.object(marked))
        try database.write { db in
            try db.execute(sql:"INSERT INTO cache VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET payload=excluded.payload,updated=excluded.updated",arguments:[scoped(cacheKey),cached,Date().timeIntervalSince1970])
            try db.execute(sql:"INSERT OR IGNORE INTO outbox(id,method,path,payload,created,retry_at,owner) VALUES(?,?,?,?,?,?,?)",arguments:[scoped("assist-"+attemptID),"POST","/v1/attempts/\(attemptID)/assistance",payload,Date().timeIntervalSince1970,0,account])
        }
    }
    func stageActivation(attempt:JSON,cacheKey:String,questions:JSON,language:String,preferenceRevision:Int) throws -> JSON {
        guard let id=attempt["id"].string,attempt["state"].string=="reserved" else { throw APIProblem(code:"invalid_activation",message:"This item is already started.",retryable:false,status:409) }
        let revision=attempt["revision"].int ?? 0
        var active=attempt.object
        active["state"] = .string("active");active["revision"] = .number(Double(revision+1));active["questions"] = questions
        active["question_language"] = .string(language);active["preference_revision"] = .number(Double(preferenceRevision));active["pending_activation"] = .bool(true)
        let body:JSON = .object(["expected_revision":.number(Double(revision)),"question_language":.string(language),"preference_revision":.number(Double(preferenceRevision))])
        let bytes=try Transport.encoder.encode(body)
        let cached=try Transport.encoder.encode(JSON.object(active))
        try database.write { db in
            try db.execute(sql:"INSERT INTO cache VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET payload=excluded.payload,updated=excluded.updated",arguments:[scoped(cacheKey),cached,Date().timeIntervalSince1970])
            try db.execute(sql:"INSERT INTO outbox(id,method,path,payload,created,retry_at,owner) VALUES(?,?,?,?,?,?,?)",arguments:[scoped("activate-"+id),"POST","/v1/attempts/\(id)/activate",bytes,Date().timeIntervalSince1970,0,account])
        }
        return .object(active)
    }
    struct Pending: Sendable { let id: String; let method: String; let path: String; let body: JSON; let retries: Int; let blocked: Bool; let error: String? }
    func pending(includeBlocked: Bool = false) throws -> [Pending] {
        try database.read { db in
            try Row.fetchAll(db, sql:"SELECT * FROM outbox WHERE owner=? AND (? OR blocked=0) AND (? OR retry_at<=?) ORDER BY rowid",arguments:[account,includeBlocked,includeBlocked,Date().timeIntervalSince1970]).map { row in
                let bytes: Data=row["payload"]
                let storedID:String=row["id"]
                return Pending(id:String(storedID.dropFirst(namespace.count)),method:row["method"],path:row["path"],body:try JSONDecoder().decode(JSON.self,from:bytes),retries:row["retries"],blocked:row["blocked"],error:row["error"])
            }
        }
    }
    /// First submitted answers come from the durable request, even after a restart.
    /// A later assistance revision must not be replaced by an older answer receipt.
    func recoverAttempt(_ value:JSON) throws -> JSON {
        guard let id=value["id"].string else { return value }
        var restored=value
        if let receipt=try get(JSON.self,for:"ack:answer-"+id),(receipt["revision"].int ?? 0)>=(value["revision"].int ?? 0) { restored=receipt }
        var fields=restored.object
        if let submitted=try pending(includeBlocked:true).first(where:{$0.id=="answer-"+id}) {
            fields["answers"]=submitted.body["answers"]
            fields["pending_submission"] = .bool(true)
        } else { fields["pending_submission"] = .bool(false) }
        return .object(fields)
    }
    func acknowledge(_ id: String, result: JSON) throws {
        // Store acknowledgement and remove operation in the same SQLite transaction.
        let bytes=try Transport.encoder.encode(result)
        try database.write { db in
            try db.execute(sql:"INSERT INTO cache VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET payload=excluded.payload,updated=excluded.updated",arguments:[scoped("ack:\(id)"),bytes,Date().timeIntervalSince1970])
            try db.execute(sql:"DELETE FROM outbox WHERE id=?",arguments:[scoped(id)])
        }
    }
    func fail(_ id: String, retryable: Bool, code: String) throws {
        try database.write { db in
            let retry=try Int.fetchOne(db,sql:"SELECT retries FROM outbox WHERE id=?",arguments:[scoped(id)]) ?? 0
            let delay=min(3600.0,pow(2,Double(min(retry,10))) * 2)
            try db.execute(sql:"UPDATE outbox SET retries=retries+1,retry_at=?,error=?,blocked=? WHERE id=?",arguments:[Date().timeIntervalSince1970+delay,code,!retryable,scoped(id)])
        }
    }
    func retry(_ id: String) throws { try database.write { db in try db.execute(sql:"UPDATE outbox SET blocked=0,retry_at=0 WHERE id=?",arguments:[scoped(id)]) } }
    func abandon(_ id: String) throws {
        let markerValue=try Transport.encoder.encode(id)
        try database.write { db in
            try db.execute(sql:"DELETE FROM outbox WHERE id=?",arguments:[scoped(id)])
            try db.execute(sql:"DELETE FROM cache WHERE key LIKE ? AND payload=?",arguments:[scoped("creation:conversation:")+"%",markerValue])
        }
    }
    func storeMedia(key: String, data: Data, expectedChecksum: String) throws -> URL {
        let digest=SHA256.hash(data:data).map { String(format:"%02x",$0) }.joined()
        guard digest == expectedChecksum else { throw APIProblem(code:"checksum_mismatch",message:"The download was incomplete. Please download it again.",retryable:true,status:0) }
        let filename=namespace.replacingOccurrences(of:":",with:"-")+digest+".media"; let target=directory.appendingPathComponent(filename)
        try data.write(to:target,options:[.atomic,.completeFileProtectionUntilFirstUserAuthentication])
        try database.write { db in try db.execute(sql:"INSERT OR REPLACE INTO media VALUES(?,?,?,?)",arguments:[scoped(key),filename,digest,data.count]) }
        return target
    }
    func mediaURL(key:String) throws -> URL? {
        guard let row=try database.read({ db in try Row.fetchOne(db,sql:"SELECT filename,checksum FROM media WHERE key=?",arguments:[scoped(key)]) }) else { return nil }
        let filename:String=row["filename"];let expected:String=row["checksum"]
        let url=directory.appendingPathComponent(filename)
        guard let data=try? Data(contentsOf:url),SHA256.hash(data:data).map({String(format:"%02x",$0)}).joined()==expected else {
            try? FileManager.default.removeItem(at:url)
            try database.write { db in try db.execute(sql:"DELETE FROM media WHERE key=?",arguments:[scoped(key)]) }
            return nil
        }
        return url
    }
    func mediaBytes() throws -> Int { try database.read { db in try Int.fetchOne(db,sql:"SELECT COALESCE(SUM(size),0) FROM media WHERE key LIKE ?",arguments:[namespace+"%"] ) ?? 0 } }
    func clearDownloads() throws {
        // Drafts, attempts, and the outbox are deliberately not eligible for eviction.
        let names=try database.read { db in try String.fetchAll(db,sql:"SELECT filename FROM media WHERE key LIKE ?",arguments:[namespace+"%"] ) }
        for name in names { try? FileManager.default.removeItem(at:directory.appendingPathComponent(name)) }
        try database.write { db in try db.execute(sql:"DELETE FROM media WHERE key LIKE ?",arguments:[namespace+"%"] ) }
    }
    func erase() throws {
        try clearDownloads()
        try database.write { db in try db.execute(sql:"DELETE FROM cache WHERE key LIKE ?",arguments:[namespace+"%"])
            try db.execute(sql:"DELETE FROM drafts WHERE id LIKE ?",arguments:[namespace+"%"])
            try db.execute(sql:"DELETE FROM outbox WHERE owner=?",arguments:[account]) }
        try database.writeWithoutTransaction { db in try db.execute(sql:"VACUUM") }
    }
}
