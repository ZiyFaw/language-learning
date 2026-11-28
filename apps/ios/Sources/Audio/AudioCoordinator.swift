import Foundation
import AVFoundation
import UIKit
import CryptoKit

@MainActor final class AudioCoordinator: NSObject, ObservableObject, AVAudioRecorderDelegate, AVAudioPlayerDelegate {
    enum State: Equatable { case idle, playing, recording, paused, interrupted, denied, failed(String) }
    @Published var state:State = .idle
    @Published var recordingURL:URL?
    @Published var elapsed:TimeInterval=0
    @Published var playbackFinished=false
    private var player:AVAudioPlayer?
    private var recorder:AVAudioRecorder?
    private var observers=[NSObjectProtocol]()
    private var timer:Timer?
    private var recordingGeneration:UInt64=0
    private let speech=AVSpeechSynthesizer()
    override init() {
        super.init()
        observers.append(NotificationCenter.default.addObserver(forName:AVAudioSession.interruptionNotification,object:nil,queue:.main) { [weak self] _ in Task { @MainActor in self?.interrupt() } })
        observers.append(NotificationCenter.default.addObserver(forName:AVAudioSession.routeChangeNotification,object:nil,queue:.main) { [weak self] notification in
            let reason=notification.userInfo?[AVAudioSessionRouteChangeReasonKey] as? UInt
            if reason==AVAudioSession.RouteChangeReason.oldDeviceUnavailable.rawValue { Task { @MainActor in self?.interrupt() } }
        })
        observers.append(NotificationCenter.default.addObserver(forName:UIApplication.didEnterBackgroundNotification,object:nil,queue:.main) { [weak self] _ in Task { @MainActor in self?.interrupt() } })
    }
    deinit { observers.forEach(NotificationCenter.default.removeObserver); timer?.invalidate() }
    func play(_ url:URL) throws {
        stopAll()
        try AVAudioSession.sharedInstance().setCategory(.playback,mode:.spokenAudio)
        try AVAudioSession.sharedInstance().setActive(true)
        do {
            player=try AVAudioPlayer(contentsOf:url);player?.delegate=self;playbackFinished=false
            guard player?.prepareToPlay()==true,player?.play()==true else { throw URLError(.cannotLoadFromNetwork) }
            state = .playing
        } catch {
            stopAll();state = .failed("Audio could not play. Try again.");throw error
        }
    }
    func pausePlayback() { player?.pause(); state = .paused }
    func replay() { playbackFinished=false;player?.currentTime=0; player?.play(); state = .playing }
    func playbackSpeed(_ speed:Float) { player?.enableRate=true; player?.rate=max(0.5,min(1.5,speed)) }
    @discardableResult func dictionaryPronunciation(_ text:String) -> Bool {
        stopAll()
        guard let voice=AVSpeechSynthesisVoice(language:"zh-CN") else { state = .failed("Mandarin voice unavailable on this device");return false }
        let utterance=AVSpeechUtterance(string:text);utterance.voice=voice;utterance.rate=0.42
        speech.speak(utterance);return true
    }
    func beginRecording(consent:Bool,account:String?=nil) async throws {
        guard consent else { throw APIProblem(code:"consent_required",message:"Allow microphone recording before starting.",retryable:false,status:403) }
        recordingGeneration &+= 1
        let permissionGeneration=recordingGeneration
        let allowed=await AVAudioApplication.requestRecordPermission()
        guard permissionGeneration==recordingGeneration,!Task.isCancelled else { throw CancellationError() }
        guard allowed else { state = .denied; throw APIProblem(code:"microphone_denied",message:"Microphone access is off. Enable it in iOS Settings; no failed attempt was recorded.",retryable:false,status:0) }
        guard UIApplication.shared.applicationState == .active else { throw APIProblem(code:"recording_interrupted",message:"Return to the app and resume practice before recording. No result was recorded.",retryable:true,status:0) }
        stopAll()
        let session=AVAudioSession.sharedInstance()
        try session.setCategory(.playAndRecord,mode:.voiceChat,options:[.defaultToSpeaker,.allowBluetooth])
        try session.setActive(true)
        let directory=try Self.recordingDirectory(account:account ?? Keychain.read()?.subject ?? "signed-out")
        try FileManager.default.createDirectory(at:directory,withIntermediateDirectories:true,attributes:[.protectionKey:FileProtectionType.complete])
        var values=URLResourceValues();values.isExcludedFromBackup=true;var excluded=directory;try excluded.setResourceValues(values)
        let url=directory.appendingPathComponent(UUID().uuidString+".m4a")
        do {
            recorder=try AVAudioRecorder(url:url,settings:[AVFormatIDKey:kAudioFormatMPEG4AAC,AVSampleRateKey:24000,AVNumberOfChannelsKey:1,AVEncoderAudioQualityKey:AVAudioQuality.high.rawValue])
            recorder?.delegate=self
            guard recorder?.record(forDuration:120)==true else { throw URLError(.cannotCreateFile) }
        } catch {
            stopAll();try? FileManager.default.removeItem(at:url);throw error
        }
        recordingURL=url; elapsed=0; state = .recording
        timer=Timer.scheduledTimer(withTimeInterval:0.2,repeats:true) { [weak self] _ in Task { @MainActor in self?.elapsed=self?.recorder?.currentTime ?? 0 } }
    }
    func finishRecording() -> URL? {
        recorder?.stop();recorder=nil;timer?.invalidate();timer=nil
        state = .paused;try? AVAudioSession.sharedInstance().setActive(false,options:.notifyOthersOnDeactivation)
        return recordingURL
    }
    func interrupt() {
        recordingGeneration &+= 1
        if state == .recording { _=finishRecording() }
        player?.pause();speech.stopSpeaking(at:.immediate);state = .interrupted
        // The conversation remains paused; this is never an incorrect response.
    }
    func stopAll() {
        recordingGeneration &+= 1
        playbackFinished=false;recorder?.stop();recorder=nil;timer?.invalidate();timer=nil;player?.stop();player=nil;speech.stopSpeaking(at:.immediate);state = .idle
        try? AVAudioSession.sharedInstance().setActive(false,options:.notifyOthersOnDeactivation)
    }
    func discardRecording(_ savedURL:URL?=nil) {
        let target=savedURL ?? recordingURL
        if let target { try? FileManager.default.removeItem(at:target) }
        if target==recordingURL { recordingURL=nil }
    }
    nonisolated func audioPlayerDidFinishPlaying(_ player:AVAudioPlayer,successfully flag:Bool) {
        Task { @MainActor in
            guard self.player === player else { return }
            self.playbackFinished=flag;self.state = flag ? .idle : .failed("Audio playback did not finish. Retry without changing your result.")
        }
    }
    nonisolated func audioRecorderDidFinishRecording(_ recorder:AVAudioRecorder,successfully flag:Bool) {
        Task { @MainActor in
            guard self.recorder === recorder else { return }
            self.timer?.invalidate();self.timer=nil;self.state=flag ? .paused : .failed("Recording interrupted. Try again; no score was changed.")
        }
    }
    private static func accountFolder(_ account:String) -> String { SHA256.hash(data:Data(account.utf8)).map { String(format:"%02x",$0) }.joined() }
    private static func recordingDirectory(account:String) throws -> URL {
        try FileManager.default.url(for:.applicationSupportDirectory,in:.userDomainMask,appropriateFor:nil,create:true)
            .appendingPathComponent("Recordings").appendingPathComponent(accountFolder(account))
    }
    /// Personal drafts persist a filename, never an arbitrary filesystem path.
    func personalRecordingURL(filename:String,account:String) -> URL? {
        guard filename.hasSuffix(".m4a"),UUID(uuidString:String(filename.dropLast(4))) != nil,
              let directory=try? Self.recordingDirectory(account:account) else { return nil }
        let candidate=directory.appendingPathComponent(filename)
        guard candidate.resolvingSymlinksInPath().deletingLastPathComponent()==directory.resolvingSymlinksInPath(),
              FileManager.default.fileExists(atPath:candidate.path) else { return nil }
        return candidate
    }
    func erasePersonalRecordings(_ account:String) throws {
        stopAll();recordingURL=nil
        let directory=try Self.recordingDirectory(account:account)
        if FileManager.default.fileExists(atPath:directory.path) { try FileManager.default.removeItem(at:directory) }
    }
    func eraseAccountRecordings(_ account:String) {
        try? erasePersonalRecordings(account)
    }
}
