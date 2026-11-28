import Foundation
import Security
import CryptoKit
import AuthenticationServices
import UIKit

struct SessionTokens: Codable { var subject: String; var accessToken: String; var refreshToken: String?; var expiresAt: Date }
enum Keychain {
    private static let service="com.ziyfaw.languagelearning.session"
    static func save(_ value: SessionTokens) throws {
        let data=try JSONEncoder().encode(value)
        let query:[String:Any]=[kSecClass as String:kSecClassGenericPassword,kSecAttrService as String:service,kSecAttrAccount as String:"session"]
        SecItemDelete(query as CFDictionary)
        var attrs=query; attrs[kSecValueData as String]=data; attrs[kSecAttrAccessible as String]=kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly
        let status=SecItemAdd(attrs as CFDictionary,nil)
        guard status==errSecSuccess else { throw NSError(domain:NSOSStatusErrorDomain,code:Int(status)) }
    }
    static func read() -> SessionTokens? {
        let q:[String:Any]=[kSecClass as String:kSecClassGenericPassword,kSecAttrService as String:service,kSecAttrAccount as String:"session",kSecReturnData as String:true,kSecMatchLimit as String:kSecMatchLimitOne]
        var result:CFTypeRef?
        guard SecItemCopyMatching(q as CFDictionary,&result)==errSecSuccess, let data=result as? Data else { return nil }
        return try? JSONDecoder().decode(SessionTokens.self,from:data)
    }
    static func clear() { SecItemDelete([kSecClass as String:kSecClassGenericPassword,kSecAttrService as String:service] as CFDictionary) }
}
/// Serializes rotating refresh credentials across reentrant API requests.
/// Invalidating a session prevents even cancellation-insensitive transports from returning it.
@MainActor final class CredentialRefresh {
    private var pending: (id: UUID, key: String, task: Task<SessionTokens, Error>)?
    func value(key: String, operation: @escaping @MainActor () async throws -> SessionTokens) async throws -> SessionTokens {
        if let pending, pending.key == key { return try await pending.task.value }
        invalidate()
        let id=UUID()
        let task=Task { @MainActor in
            try Task.checkCancellation()
            let result=try await operation()
            try Task.checkCancellation()
            return result
        }
        pending=(id,key,task)
        defer { if pending?.id == id { pending=nil } }
        return try await task.value
    }
    func invalidate() { pending?.task.cancel(); pending=nil }
}

@MainActor final class Authentication: NSObject, ObservableObject, ASWebAuthenticationPresentationContextProviding {
    @Published var signedIn=Keychain.read() != nil
    private var session:ASWebAuthenticationSession?
    private let refreshes=CredentialRefresh()
    private var sessionRevision=UUID()
    private var active=true
    private var transport=URLSession(configuration:.ephemeral)
    deinit { transport.invalidateAndCancel() }
    private func activate() {
        if !active { transport=URLSession(configuration:.ephemeral);active=true }
    }
    var account: String { Keychain.read()?.subject ?? "signed-out" }
    func presentationAnchor(for session: ASWebAuthenticationSession) -> ASPresentationAnchor {
        UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }.flatMap(\.windows).first(where: \.isKeyWindow) ?? ASPresentationAnchor()
    }
    func signIn() async throws {
        activate()
        refreshes.invalidate()
        let revision=UUID();sessionRevision=revision
        guard let authorize=Bundle.main.object(forInfoDictionaryKey:"OIDCAuthorizeURL") as? String, authorize.hasPrefix("https://"),
              let client=Bundle.main.object(forInfoDictionaryKey:"OIDCClientID") as? String, !client.isEmpty,
              let redirect=Bundle.main.object(forInfoDictionaryKey:"OIDCRedirectURL") as? String,
              var url=URLComponents(string:authorize) else { throw APIProblem(code:"identity_unconfigured",message:"The identity service is not configured for this build.",retryable:false,status:0) }
        let state=UUID().uuidString
        var random=[UInt8](repeating:0,count:32)
        guard SecRandomCopyBytes(kSecRandomDefault,random.count,&random)==errSecSuccess else { throw URLError(.cannotCreateFile) }
        let verifier=Data(random).base64URL
        let challenge=Data(SHA256.hash(data:Data(verifier.utf8))).base64URL
        url.queryItems=[.init(name:"response_type",value:"code"),.init(name:"client_id",value:client),.init(name:"redirect_uri",value:redirect),.init(name:"scope",value:"openid email profile"),.init(name:"state",value:state),.init(name:"code_challenge",value:challenge),.init(name:"code_challenge_method",value:"S256")]
        guard let authURL=url.url else { throw URLError(.badURL) }
        let callback:URL=try await withCheckedThrowingContinuation { continuation in
            self.session=ASWebAuthenticationSession(url:authURL,callbackURLScheme:URL(string:redirect)?.scheme) { result,error in
                if let result { continuation.resume(returning:result) } else { continuation.resume(throwing:error ?? URLError(.cancelled)) }
            }
            self.session?.presentationContextProvider=self
            self.session?.prefersEphemeralWebBrowserSession=true
            if self.session?.start() != true { continuation.resume(throwing:URLError(.cannotConnectToHost)) }
        }
        guard active,sessionRevision==revision else { throw CancellationError() }
        let query=URLComponents(url:callback,resolvingAgainstBaseURL:false)?.queryItems ?? []
        guard query.first(where:{$0.name=="state"})?.value==state, let code=query.first(where:{$0.name=="code"})?.value else { throw APIProblem(code:"invalid_login",message:"The sign-in response could not be verified.",retryable:false,status:401) }
        let tokens=try await exchange(["grant_type":"authorization_code","code":code,"code_verifier":verifier,"client_id":client,"redirect_uri":redirect],previous:nil)
        guard sessionRevision==revision else { throw CancellationError() }
        try Keychain.save(tokens)
        signedIn=true
    }
    private func exchange(_ fields:[String:String],previous:SessionTokens?) async throws -> SessionTokens {
        guard active else { throw CancellationError() }
        guard let raw=Bundle.main.object(forInfoDictionaryKey:"OIDCTokenURL") as? String, let url=URL(string:raw),url.scheme=="https" else { throw URLError(.badURL) }
        var parts=URLComponents(); parts.queryItems=fields.map { URLQueryItem(name:$0.key,value:$0.value) }
        var request=URLRequest(url:url); request.httpMethod="POST"; request.setValue("application/x-www-form-urlencoded",forHTTPHeaderField:"Content-Type"); request.httpBody=parts.percentEncodedQuery?.data(using:.utf8)
        let (data,response)=try await transport.data(for:request)
        guard (response as? HTTPURLResponse)?.statusCode==200 else { throw APIProblem(code:"login_expired",message:"Please sign in again.",retryable:false,status:401) }
        let result=try JSONDecoder().decode(JSON.self,from:data)
        guard let token=result["id_token"].string else { throw URLError(.cannotParseResponse) }
        let segments=token.split(separator:".")
        guard segments.count==3 else { throw URLError(.cannotParseResponse) }
        var encoded=String(segments[1]).replacingOccurrences(of:"-",with:"+").replacingOccurrences(of:"_",with:"/")
        encoded += String(repeating:"=",count:(4-encoded.count%4)%4)
        guard let claimsData=Data(base64Encoded:encoded),let claims=try? JSONDecoder().decode(JSON.self,from:claimsData),let subject=claims["sub"].string,let issuer=claims["iss"].string else { throw URLError(.cannotParseResponse) }
        // Claims are used only for cache partitioning; server validates signature, issuer and audience.
        let account=issuer+"|"+subject
        guard previous == nil || previous?.subject == account else { throw APIProblem(code:"identity_changed",message:"Please sign in again.",retryable:false,status:401) }
        return SessionTokens(subject:account,accessToken:token,refreshToken:result["refresh_token"].string ?? previous?.refreshToken,expiresAt:Date().addingTimeInterval(Double(result["expires_in"].int ?? 3600)))
    }
    func accessToken() async throws -> String {
        guard active else { throw CancellationError() }
        guard let tokens=Keychain.read() else { throw APIProblem(code:"sign_in_required",message:"Sign in to synchronize your learning.",retryable:false,status:401) }
        if tokens.expiresAt.timeIntervalSinceNow < 60, let refresh=tokens.refreshToken,
           let client=Bundle.main.object(forInfoDictionaryKey:"OIDCClientID") as? String {
            let revision=sessionRevision
            _=try await refreshes.value(key:tokens.subject+"|"+refresh) { [self] in
                let updated=try await exchange(["grant_type":"refresh_token","refresh_token":refresh,"client_id":client],previous:tokens)
                try Task.checkCancellation()
                guard sessionRevision==revision, Keychain.read()?.subject==tokens.subject, Keychain.read()?.refreshToken==refresh else { throw CancellationError() }
                try Keychain.save(updated)
                return updated
            }
        }
        guard let current=Keychain.read(),current.subject==tokens.subject else { throw CancellationError() }
        return current.accessToken
    }
    #if DEBUG
    func useDevelopmentAccount(_ subject:String) throws {
        guard !subject.isEmpty, subject.allSatisfy({$0.isLetter || $0.isNumber || $0=="-"}) else { throw URLError(.userAuthenticationRequired) }
        activate()
        refreshes.invalidate();sessionRevision=UUID()
        try Keychain.save(.init(subject:"development|"+subject,accessToken:"dev:\(subject)",expiresAt:Date().addingTimeInterval(86400)))
        signedIn=true
    }
    #endif
    func suspend() { active=false;refreshes.invalidate();sessionRevision=UUID();session?.cancel();session=nil;transport.invalidateAndCancel() }
    func signOut() { suspend();Keychain.clear();signedIn=false }
}
private extension Data { var base64URL:String { base64EncodedString().replacingOccurrences(of:"+",with:"-").replacingOccurrences(of:"/",with:"_").replacingOccurrences(of:"=",with:"") } }
