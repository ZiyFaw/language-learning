import Foundation

enum Skill: String, CaseIterable, Codable, Identifiable, Sendable {
    case listening, reading, speaking, writing
    var id: String { rawValue }
    var title: String { rawValue.capitalized }
    var symbol: String {
        switch self { case .listening: "ear"; case .reading: "book"; case .speaking: "mic"; case .writing: "pencil" }
    }
    static func ordered(_ skills: Set<Skill>) -> [Skill] { allCases.filter(skills.contains) }
}

struct Preferences: Codable, Equatable, Sendable {
    var language = "zh-Hans"
    var enabledModules = Skill.allCases
    var revision = 0
    var timezone = TimeZone.current.identifier
    var dailyMinutes = 20
    var goalFrequency = 3000
    var pinyinEnabled = true
    var audioSpeed = 1.0
    var autoplayAudio = false
    var questionLanguage = "en"
    var script = "Hans"
    var reminders = false
    var quietStart = 22
    var quietEnd = 8
    var aiConsent = false
    var microphoneConsent = false
    var interests = [String]()
    var paused: Bool { enabledModules.isEmpty }
}

struct ExactScore: Codable, Equatable, Sendable {
    let numerator: Int
    let denominator: Int
    var display: String { denominator > 0 ? String(format: "%.1f%%", 100 * Double(numerator) / Double(denominator)) : "Not assessed" }
}
struct Cycle: Codable, Identifiable, Sendable {
    let id: String
    let senseId: String
    let requiredModules: [Skill]
    let preferenceRevision: Int
    let policyVersion: String
    var revision: Int
    var state: String
    var scopeLabel: String { requiredModules.map(\.title).joined(separator: ", ") }
    func differs(from preferences: Preferences) -> Bool { requiredModules != preferences.enabledModules }
}
struct Lexeme: Codable, Identifiable, Sendable {
    let id: String
    let language: String
    let form: String
    let alternateForms: [String]
    let pronunciations: [String]
    let senses: [Sense]
    let frequency: [Frequency]
    let classifications: [Classification]
    struct Sense: Codable, Identifiable, Sendable {
        let id: String
        let meaning: String
        let usagePatterns: [String]
        let common: Bool
    }
    struct Frequency: Codable, Sendable { let dataset: String; let version: String; let rank: Int; let license: String; let source: String }
    struct Classification: Codable, Sendable { let framework: String; let edition: String; let level: String?; let source: String }
}
struct TextSpan: Codable, Equatable, Sendable {
    let start: Int
    let end: Int
    let text: String
    static func selection(in text:String,range:NSRange) -> TextSpan? {
        let units=Array(text.utf16)
        guard range.location>=0,range.length>0,range.location<=units.count,range.length<=units.count-range.location else { return nil }
        let end=range.location+range.length
        func boundary(_ index:Int) -> Bool {
            guard index>0,index<units.count else { return true }
            return !((0xD800...0xDBFF).contains(units[index-1]) && (0xDC00...0xDFFF).contains(units[index]))
        }
        guard boundary(range.location),boundary(end),let swiftRange=Range(range,in:text) else { return nil }
        let selected=String(text[swiftRange])
        guard selected.utf16.count==range.length else { return nil }
        return .init(start:range.location,end:end,text:selected)
    }
    func valid(in source:String) -> Bool {
        guard start>=0,end>start,let resolved=Self.selection(in:source,range:NSRange(location:start,length:end-start)) else { return false }
        return resolved==self
    }
}
struct ContentAsset: Codable, Identifiable, Sendable {
    let id: String
    let version: Int
    let familyId: String
    let language: String
    let skill: Skill
    let senseId: String
    let usagePatternId: String
    let text: String
    let questions: [Question]
    let tokens: [Token]
    let supportSenseIds: [String]
    let audioKey: String?
    let checksum: String
    let status: String
    let demo: Bool
    let estimatedSeconds: Int
    struct Question: Codable, Identifiable, Sendable {
        let id:String; let prompt:String; let options:[String]; let answer:Int; let evidence:TextSpan; let testsTarget:Bool
        let baseLanguage:String?
        let localizedVersions:[String:Localization]?
        struct Localization:Codable,Sendable { let prompt:String;let options:[String] }
        func localized(_ language:String) throws -> Question {
            if language==(baseLanguage ?? "en") { return self }
            guard let version=localizedVersions?[language],version.options.count==options.count else { throw APIProblem(code:"question_language_unavailable",message:"This downloaded item has no reviewed questions in your chosen language. Connect to select compatible content or change the language for your next item.",retryable:false,status:422) }
            return Question(id:id,prompt:version.prompt,options:version.options,answer:answer,evidence:evidence,testsTarget:testsTarget,baseLanguage:language,localizedVersions:localizedVersions)
        }
    }
    struct Token: Codable, Identifiable, Sendable { let id: String; let span: TextSpan; let lexemeIds: [String]; let senseIds: [String] }
}

enum JSON: Codable, Equatable, Sendable {
    case string(String), number(Double), bool(Bool), object([String:JSON]), array([JSON]), null
    init(from decoder: Decoder) throws {
        let c = try decoder.singleValueContainer()
        if c.decodeNil() { self = .null }
        else if let v = try? c.decode(Bool.self) { self = .bool(v) }
        else if let v = try? c.decode(Double.self) { self = .number(v) }
        else if let v = try? c.decode(String.self) { self = .string(v) }
        else if let v = try? c.decode([JSON].self) { self = .array(v) }
        else { self = .object(try c.decode([String:JSON].self)) }
    }
    func encode(to encoder: Encoder) throws {
        var c = encoder.singleValueContainer()
        switch self {
        case .string(let v): try c.encode(v)
        case .number(let v): try c.encode(v)
        case .bool(let v): try c.encode(v)
        case .object(let v): try c.encode(v)
        case .array(let v): try c.encode(v)
        case .null: try c.encodeNil()
        }
    }
    subscript(_ key: String) -> JSON { if case .object(let v) = self { return v[key] ?? .null }; return .null }
    var string: String? { if case .string(let v) = self { return v }; return nil }
    var int: Int? { if case .number(let v) = self { return Int(v) }; return nil }
    var bool: Bool? { if case .bool(let v) = self { return v }; return nil }
    var array: [JSON] { if case .array(let v) = self { return v }; return [] }
    var object: [String:JSON] { if case .object(let v) = self { return v }; return [:] }
    func decode<T: Decodable>(_ type: T.Type) throws -> T { try Transport.decoder.decode(type, from: Transport.encoder.encode(self)) }
}
enum Transport {
    static var encoder: JSONEncoder { let e=JSONEncoder(); e.keyEncodingStrategy = .convertToSnakeCase; e.dateEncodingStrategy = .iso8601; e.outputFormatting = [.sortedKeys]; return e }
    static var decoder: JSONDecoder { let d=JSONDecoder(); d.keyDecodingStrategy = .convertFromSnakeCase; d.dateDecodingStrategy = .iso8601; return d }
    static func json<T: Encodable>(_ value: T) throws -> JSON { try JSONDecoder().decode(JSON.self, from: encoder.encode(value)) }
}

struct APIProblem: Error, LocalizedError, Sendable {
    var code: String
    var message: String
    var retryable: Bool
    var status: Int
    var errorDescription: String? { message }
    var conflict: Bool { status == 409 }
}

enum ReminderPolicy {
    static func nextDate(now: Date, preferences: Preferences, dueCount: Int) -> Date? {
        guard preferences.reminders, !preferences.paused, dueCount > 0 else { return nil }
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = TimeZone(identifier: preferences.timezone) ?? .current
        // Schedule at the first hour outside quiet time; DST handled by Calendar.
        let preferred = 18
        func quiet(_ hour: Int) -> Bool {
            if preferences.quietStart == preferences.quietEnd { return false }
            if preferences.quietStart < preferences.quietEnd { return (preferences.quietStart..<preferences.quietEnd).contains(hour) }
            return hour >= preferences.quietStart || hour < preferences.quietEnd
        }
        let hour = quiet(preferred) ? preferences.quietEnd : preferred
        return calendar.nextDate(after: now, matching: DateComponents(hour: hour, minute: 0), matchingPolicy: .nextTime)
    }
}
