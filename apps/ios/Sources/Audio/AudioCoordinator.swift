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
    private let speech=AVSpeechSynthesizer()
    override init() {
        super.init()
        observers.append(NotificationCenter.default.addObserver(forName:AVAudioSession.interruptionNotification,object:nil,queue:.main) { [weak self] _ in Task { @MainActor in self?.interrupt() } })
        observers.append(NotificationCenter.default.addObserver(forName:AVAudioSession.routeChangeNotification,object:nil,queue:.main) { [weak self] notification in
            let reason=notification.userInfo?[AVAudioSessionRouteChangeReasonKey] as? UInt
            if reason==AVAudioSession.RouteChangeReason.oldDeviceUnavailable.rawValue { Task { @MainActor in self?.interrupt() } }
        })
        observers.append(NotificationCenter.default.addObserver(forName:UIApplication.didEnterBackgroundNotification,object:nil,queue:.main) { [weak self] _ in Task { @MainActor in self?.interrupt() } })
        removeExpiredRecordings()
    }
    deinit { observers.forEach(NotificationCenter.default.removeObserver); timer?.invalidate() }
    func play(_ url:URL) throws {
        stopAll()
        try AVAudioSession.sharedInstance().setCategory(.playback,mode:.spokenAudio)
        try AVAudioSession.sharedInstance().setActive(true)
        player=try AVAudioPlayer(contentsOf:url);player?.delegate=self;playbackFinished=false; player?.prepareToPlay(); player?.play(); state = .playing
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
    func beginRecording(consent:Bool) async throws {
        guard consent else { throw APIProblem(code:"consent_required",message:"Enable microphone and AI processing consent before recording.",retryable:false,status:403) }
        let allowed=await AVAudioApplication.requestRecordPermission()
        guard allowed else { state = .denied; throw APIProblem(code:"microphone_denied",message:"Microphone access is off. Enable it in iOS Settings; no failed attempt was recorded.",retryable:false,status:0) }
        stopAll()
        let session=AVAudioSession.sharedInstance()
        try session.setCategory(.playAndRecord,mode:.voiceChat,options:[.defaultToSpeaker,.allowBluetooth])
        try session.setActive(true)
        let directory=try FileManager.default.url(for:.applicationSupportDirectory,in:.userDomainMask,appropriateFor:nil,create:true).appendingPathComponent("Recordings").appendingPathComponent(Self.accountFolder(Keychain.read()?.subject ?? "signed-out"))
        try FileManager.default.createDirectory(at:directory,withIntermediateDirectories:true,attributes:[.protectionKey:FileProtectionType.complete])
        var values=URLResourceValues();values.isExcludedFromBackup=true;var excluded=directory;try excluded.setResourceValues(values)
        let url=directory.appendingPathComponent(UUID().uuidString+".m4a")
        recorder=try AVAudioRecorder(url:url,settings:[AVFormatIDKey:kAudioFormatMPEG4AAC,AVSampleRateKey:24000,AVNumberOfChannelsKey:1,AVEncoderAudioQualityKey:AVAudioQuality.high.rawValue])
        recorder?.delegate=self
        guard recorder?.record(forDuration:120)==true else { throw URLError(.cannotCreateFile) }
        recordingURL=url; elapsed=0; state = .recording
        timer=Timer.scheduledTimer(withTimeInterval:0.2,repeats:true) { [weak self] _ in Task { @MainActor in self?.elapsed=self?.recorder?.currentTime ?? 0 } }
    }
    func finishRecording() -> URL? {
        recorder?.stop();timer?.invalidate();timer=nil
        state = .paused;try? AVAudioSession.sharedInstance().setActive(false,options:.notifyOthersOnDeactivation)
        return recordingURL
    }
    func interrupt() {
        if state == .recording { _=finishRecording() }
        player?.pause();speech.stopSpeaking(at:.immediate);state = .interrupted
        // The conversation remains paused; this is never an incorrect response.
    }
    func stopAll() {
        playbackFinished=false;recorder?.stop();timer?.invalidate();timer=nil;player?.stop();speech.stopSpeaking(at:.immediate);state = .idle
        try? AVAudioSession.sharedInstance().setActive(false,options:.notifyOthersOnDeactivation)
    }
    func discardRecording() { if let recordingURL { try? FileManager.default.removeItem(at:recordingURL) };recordingURL=nil }
    nonisolated func audioPlayerDidFinishPlaying(_ player:AVAudioPlayer,successfully flag:Bool) {
        Task { @MainActor in self.playbackFinished=flag;self.state = flag ? .idle : .failed("Audio playback did not finish. Retry without changing your result.") }
    }
    nonisolated func audioRecorderDidFinishRecording(_ recorder:AVAudioRecorder,successfully flag:Bool) {
        Task { @MainActor in self.timer?.invalidate();self.timer=nil;self.state=flag ? .paused : .failed("Recording interrupted. Try again; no score was changed.") }
    }
    private static func accountFolder(_ account:String) -> String { SHA256.hash(data:Data(account.utf8)).map { String(format:"%02x",$0) }.joined() }
    func eraseAccountRecordings(_ account:String) {
        stopAll();recordingURL=nil
        if let directory=try? FileManager.default.url(for:.applicationSupportDirectory,in:.userDomainMask,appropriateFor:nil,create:true).appendingPathComponent("Recordings").appendingPathComponent(Self.accountFolder(account)) { try? FileManager.default.removeItem(at:directory) }
    }
    private func removeExpiredRecordings() {
        guard let root=try? FileManager.default.url(for:.applicationSupportDirectory,in:.userDomainMask,appropriateFor:nil,create:true).appendingPathComponent("Recordings"),let files=FileManager.default.enumerator(at:root,includingPropertiesForKeys:[.creationDateKey,.isRegularFileKey]) else { return }
        for case let file as URL in files { if let date=try? file.resourceValues(forKeys:[.creationDateKey]).creationDate,Date().timeIntervalSince(date)>86400 { try? FileManager.default.removeItem(at:file) } }
    }
}
