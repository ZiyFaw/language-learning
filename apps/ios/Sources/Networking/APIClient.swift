import Foundation
import Network

@MainActor final class APIClient: ObservableObject {
    let baseURL: URL
    let authentication: Authentication
    let store: LocalStore
    @Published var online=true
    @Published var pendingCount=0
    @Published var conflicts=[LocalStore.Pending]()
    private let monitor=NWPathMonitor()
    private var inFlight=Set<String>()
    private var flushing=false
    private var retryTask:Task<Void,Never>?
    private var active=true
    let transport=URLSession(configuration:.ephemeral)
    init(authentication: Authentication, store: LocalStore) {
        self.authentication=authentication; self.store=store
        let configured=Bundle.main.object(forInfoDictionaryKey:"APIBaseURL") as? String ?? ""
        self.baseURL=URL(string:configured) ?? URL(string:"https://localhost:8000")!
        monitor.pathUpdateHandler={ [weak self] path in Task { @MainActor in
            self?.online=path.status == .satisfied
            if path.status == .satisfied { await self?.flush() }
        } }
        monitor.start(queue:DispatchQueue(label:"learning.network"))
        refreshPending()
        retryTask=Task { [weak self] in
            while !Task.isCancelled {
                do { try await Task.sleep(for:.seconds(5)) } catch { return }
                guard let self else { return }
                await self.flush()
            }
        }
    }
    deinit { monitor.cancel();retryTask?.cancel();transport.invalidateAndCancel() }
    /// Leaving connected learning stops its network work without discarding the outbox.
    func stop() {
        active=false;monitor.cancel();retryTask?.cancel();transport.invalidateAndCancel()
    }
    func request(_ path:String) async throws -> JSON { try await request("GET",path) }
    func mutate(_ path:String,body:JSON,key:String?=nil) async throws -> JSON { try await mutate("POST",path,body:body,key:key) }
    func request(_ method:String,_ path:String,body:JSON?=nil,key:String?=nil) async throws -> JSON {
        guard active else { throw CancellationError() }
        guard path.hasPrefix("/v1/"), !path.contains(".."), var components=URLComponents(url:baseURL,resolvingAgainstBaseURL:false) else { throw URLError(.badURL) }
        let parts=path.split(separator:"?",maxSplits:1,omittingEmptySubsequences:false)
        components.path=String(parts[0]); components.percentEncodedQuery=parts.count==2 ? String(parts[1]) : nil
        guard let url=components.url else { throw URLError(.badURL) }
        #if !DEBUG
        guard url.scheme=="https" else { throw URLError(.secureConnectionFailed) }
        #endif
        let requestAccount=authentication.account
        var request=URLRequest(url:url); request.httpMethod=method; request.timeoutInterval=30
        request.setValue("Bearer \(try await authentication.accessToken())",forHTTPHeaderField:"Authorization")
        guard active else { throw CancellationError() }
        guard requestAccount==authentication.account,requestAccount==store.account else { throw APIProblem(code:"account_changed",message:"Your account changed. Reopen the activity.",retryable:false,status:409) }
        request.setValue("application/json",forHTTPHeaderField:"Accept")
        if let body { request.httpBody=try Transport.encoder.encode(body); request.setValue("application/json",forHTTPHeaderField:"Content-Type") }
        if let key { request.setValue(key,forHTTPHeaderField:"Idempotency-Key") }
        let (data,response)=try await transport.data(for:request)
        guard requestAccount==authentication.account,requestAccount==store.account else { throw APIProblem(code:"account_changed",message:"Your account changed. Reopen the activity.",retryable:false,status:409) }
        guard let http=response as? HTTPURLResponse else { throw URLError(.badServerResponse) }
        let result=data.isEmpty ? JSON.object([:]) : (try JSONDecoder().decode(JSON.self,from:data))
        guard (200..<300).contains(http.statusCode) else {
            let error=result["error"] == .null ? (result["detail"] == .null ? result : result["detail"]) : result["error"]
            throw APIProblem(code:error["code"].string ?? "http_\(http.statusCode)",message:error["message"].string ?? "Request could not finish (\(http.statusCode)). Your work is preserved.",retryable:error["retryable"].bool ?? (http.statusCode>=500 || http.statusCode==429),status:http.statusCode)
        }
        return result
    }
    func cached(_ path:String) async throws -> JSON {
        do { let result=try await request(path); try store.put(result,for:path); return result }
        catch { if let cached=try store.get(JSON.self,for:path) { return cached }; throw error }
    }
    /// Mutations are durable first. Failure leaves the exact request available for retry.
    func mutate(_ method:String,_ path:String,body:JSON,key:String?=nil) async throws -> JSON {
        guard active else { throw CancellationError() }
        guard store.account==authentication.account else { throw APIProblem(code:"account_changed",message:"Wait for your account to finish loading.",retryable:false,status:409) }
        let operation=try store.enqueue(method:method,path:path,body:body,id:key ?? UUID().uuidString)
        refreshPending()
        let queued=try store.pending(includeBlocked:true)
        if let index=queued.firstIndex(where:{$0.id==operation}),queued.prefix(index).contains(where:{ Self.resourceKey($0.path)==Self.resourceKey(path) }) {
            throw APIProblem(code:"causal_operation_pending",message:"This operation is saved and will synchronize after the earlier change to this activity.",retryable:true,status:0)
        }
        inFlight.insert(operation); defer { inFlight.remove(operation); refreshPending() }
        do {
            let result=try await request(method,path,body:body,key:operation)
            try store.acknowledge(operation,result:result)
            return result
        } catch {
            let problem=error as? APIProblem
            try store.fail(operation,retryable:problem?.retryable ?? true,code:problem?.code ?? "network_unavailable")
            throw error
        }
    }
    func flush() async {
        guard active,!flushing,authentication.signedIn,online,store.account==authentication.account else { return }
        flushing=true; defer { flushing=false; refreshPending() }
        do {
            let due=Set(try store.pending().map(\.id))
            var waitingResources=Set<String>()
            for operation in try store.pending(includeBlocked:true) {
                guard active else { return }
                let resource=Self.resourceKey(operation.path)
                if operation.blocked || !due.contains(operation.id) || inFlight.contains(operation.id) { waitingResources.insert(resource);continue }
                if waitingResources.contains(resource) { continue }
                do {
                    let result=try await request(operation.method,operation.path,body:operation.body,key:operation.id)
                    try store.acknowledge(operation.id,result:result)
                } catch {
                    let problem=error as? APIProblem
                    try store.fail(operation.id,retryable:problem?.retryable ?? true,code:problem?.code ?? "network_unavailable")
                    waitingResources.insert(resource)
                }
            }
        } catch { /* No learner content or credentials sent to telemetry. */ }
    }
    private static func resourceKey(_ path:String) -> String { path.split(separator:"/").prefix(3).joined(separator:"/") }
    func refreshPending() {
        let operations=(try? store.pending(includeBlocked:true)) ?? []
        pendingCount=operations.count; conflicts=operations.filter(\.blocked)
    }
    func fetchMedia(_ key:String) async throws -> URL {
        if let url=try store.mediaURL(key:key) { return url }
        let account=authentication.account
        let escaped=key.addingPercentEncoding(withAllowedCharacters:.urlPathAllowed) ?? key
        let descriptor=try await request("/v1/media/\(escaped)")
        guard let raw=descriptor["url"].string,let url=URL(string:raw),let checksum=descriptor["checksum"].string else { throw APIProblem(code:"media_unavailable",message:"Audio is not available. Your activity is still pending.",retryable:true,status:0) }
        #if !DEBUG
        guard url.scheme=="https" else { throw URLError(.secureConnectionFailed) }
        #endif
        var mediaRequest=URLRequest(url:url)
        if descriptor["requires_authorization"].bool==true {
            guard url.scheme==baseURL.scheme,url.host==baseURL.host,url.port==baseURL.port else { throw URLError(.userAuthenticationRequired) }
            mediaRequest.setValue("Bearer \(try await authentication.accessToken())",forHTTPHeaderField:"Authorization")
        }
        guard account==authentication.account,account==store.account else { throw URLError(.cancelled) }
        let (data,response)=try await transport.data(for:mediaRequest)
        guard account==authentication.account,account==store.account,(response as? HTTPURLResponse)?.statusCode==200 else { throw URLError(.cannotLoadFromNetwork) }
        return try store.storeMedia(key:key,data:data,expectedChecksum:checksum)
    }
    func tutorSpeech(conversation:JSON) async throws -> URL {
        guard let id=conversation["id"].string else { throw URLError(.badURL) }
        let descriptor=try await mutate("/v1/conversations/\(id)/speech",body:.object(["expected_revision":.number(Double(conversation["revision"].int ?? 0))]),key:"speech-\(id)-\(conversation["revision"].int ?? 0)")
        guard let key=descriptor["audio_key"].string,let raw=descriptor["url"].string,let url=URL(string:raw),let checksum=descriptor["checksum"].string else { throw URLError(.cannotParseResponse) }
        #if !DEBUG
        guard url.scheme=="https" else { throw URLError(.secureConnectionFailed) }
        #endif
        if let local=try store.mediaURL(key:key) { return local }
        let account=authentication.account
        let (data,response)=try await transport.data(from:url)
        guard account==authentication.account,account==store.account,(response as? HTTPURLResponse)?.statusCode==200 else { throw URLError(.cancelled) }
        return try store.storeMedia(key:key,data:data,expectedChecksum:checksum)
    }
    func uploadAudio(_ url:URL,conversationID:String) async throws -> String { try await uploadAudio(url,resourcePath:"conversations/"+conversationID) }
    func uploadDiagnosticAudio(_ url:URL,diagnosticID:String) async throws -> String { try await uploadAudio(url,resourcePath:"diagnostic/"+diagnosticID) }
    private func uploadAudio(_ url:URL,resourcePath:String) async throws -> String {
        let data=try Data(contentsOf:url)
        guard data.count<=8_388_608 else { throw APIProblem(code:"recording_too_large",message:"Please record a shorter response.",retryable:false,status:413) }
        let requestAccount=authentication.account
        guard requestAccount==store.account else { throw APIProblem(code:"account_changed",message:"Wait for your account to finish loading.",retryable:false,status:409) }
        let uploadCacheKey="audio-upload:"+resourcePath+":"+url.lastPathComponent
        let uploadKey=(try store.get(String.self,for:uploadCacheKey)) ?? UUID().uuidString
        try store.put(uploadKey,for:uploadCacheKey)
        var request=URLRequest(url:baseURL.appendingPathComponent("v1/\(resourcePath)/audio"))
        request.httpMethod="POST"; request.timeoutInterval=60
        request.setValue("Bearer \(try await authentication.accessToken())",forHTTPHeaderField:"Authorization")
        guard requestAccount==authentication.account,requestAccount==store.account else { throw APIProblem(code:"account_changed",message:"Account changed before upload.",retryable:false,status:409) }
        request.setValue("audio/mp4",forHTTPHeaderField:"Content-Type")
        request.setValue("true",forHTTPHeaderField:"X-Microphone-Consent")
        request.setValue(uploadKey,forHTTPHeaderField:"Idempotency-Key")
        let (result,response)=try await transport.upload(for:request,from:data)
        guard requestAccount==authentication.account,requestAccount==store.account else { throw APIProblem(code:"account_changed",message:"Account changed during upload. Reopen your own session.",retryable:false,status:409) }
        guard let http=response as? HTTPURLResponse,(200..<300).contains(http.statusCode) else { throw APIProblem(code:"audio_upload_pending",message:"Recording saved. Audio upload could not finish; retry while connected.",retryable:true,status:503) }
        let json=try JSONDecoder().decode(JSON.self,from:result)
        guard let key=json["audio_key"].string else { throw URLError(.cannotParseResponse) }
        return key
    }
}
