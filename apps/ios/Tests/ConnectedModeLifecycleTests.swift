import XCTest
@testable import LanguageLearning

final class ConnectedModeLifecycleTests: XCTestCase {
    @MainActor func testLeavingConnectedModePreventsRequestsAndNewOutboxWork() async throws {
        let directory = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: directory) }
        let store = try LocalStore(directory: directory, account: "isolated-lifecycle-test")
        let authentication = Authentication()
        let api = APIClient(authentication: authentication, store: store)
        api.stop()
        do {
            _ = try await api.request("/v1/preferences")
            XCTFail("A stopped connected client must not send a request")
        } catch is CancellationError {} catch { XCTFail("Expected cancellation, received \(error)") }
        do {
            _ = try await api.mutate("/v1/cycles", body: .object([:]))
            XCTFail("A stopped connected client must not enqueue work")
        } catch is CancellationError {} catch { XCTFail("Expected cancellation, received \(error)") }
        XCTAssertTrue(try store.pending(includeBlocked: true).isEmpty)
        authentication.suspend()
        do {
            _ = try await authentication.accessToken()
            XCTFail("Suspended authentication must not refresh credentials")
        } catch is CancellationError {} catch { XCTFail("Expected cancellation, received \(error)") }
    }
}
