import XCTest
@testable import LanguageLearning

@MainActor private final class RefreshEndpoint {
    private var continuation: CheckedContinuation<SessionTokens, Error>?
    private var started: CheckedContinuation<Void, Never>?
    private(set) var calls=0
    func request() async throws -> SessionTokens {
        calls += 1
        started?.resume();started=nil
        return try await withCheckedThrowingContinuation { continuation=$0 }
    }
    func waitUntilStarted() async {
        if calls>0 { return }
        await withCheckedContinuation { started=$0 }
    }
    func complete(_ tokens:SessionTokens) { continuation?.resume(returning:tokens);continuation=nil }
}

final class AuthenticationTests:XCTestCase {
    @MainActor func testConcurrentRequestsExchangeRotatingRefreshTokenOnce() async throws {
        let gate=CredentialRefresh(), endpoint=RefreshEndpoint()
        let first=Task { try await gate.value(key:"account-A/old-refresh") { try await endpoint.request() } }
        await endpoint.waitUntilStarted()
        let joined=expectation(description:"Second API request reached the refresh gate")
        let second=Task {
            joined.fulfill()
            return try await gate.value(key:"account-A/old-refresh") { try await endpoint.request() }
        }
        await fulfillment(of:[joined],timeout:2)
        endpoint.complete(.init(subject:"account-A",accessToken:"new-access",refreshToken:"rotated-refresh",expiresAt:Date().addingTimeInterval(3600)))
        let a=try await first.value,b=try await second.value
        XCTAssertEqual(endpoint.calls,1)
        XCTAssertEqual(a.refreshToken,"rotated-refresh")
        XCTAssertEqual(b.accessToken,a.accessToken)
    }

    @MainActor func testSignOutInvalidationRejectsLateTransportCompletion() async throws {
        let gate=CredentialRefresh(), endpoint=RefreshEndpoint()
        let old=Task { try await gate.value(key:"account-A/old-refresh") { try await endpoint.request() } }
        await endpoint.waitUntilStarted()
        gate.invalidate()
        let new=try await gate.value(key:"account-B/new-refresh") {
            SessionTokens(subject:"account-B",accessToken:"B-access",refreshToken:"B-refresh",expiresAt:Date())
        }
        // Simulate a transport which returns after cancellation, as an uncertain request can.
        endpoint.complete(.init(subject:"account-A",accessToken:"late-A",refreshToken:"late-refresh",expiresAt:Date()))
        do { _=try await old.value;XCTFail("A cancelled identity must not be restored") }
        catch { XCTAssertTrue(error is CancellationError) }
        XCTAssertEqual(new.subject,"account-B")
    }

    @MainActor func testFailedRefreshDoesNotPoisonNextAttempt() async throws {
        let gate=CredentialRefresh()
        do { _=try await gate.value(key:"A") { throw URLError(.notConnectedToInternet) };XCTFail("Expected provider failure") }
        catch { XCTAssertEqual((error as? URLError)?.code,.notConnectedToInternet) }
        let retried=try await gate.value(key:"A") { SessionTokens(subject:"A",accessToken:"retry",expiresAt:Date()) }
        XCTAssertEqual(retried.accessToken,"retry")
    }
}
