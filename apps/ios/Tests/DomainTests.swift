import XCTest
@testable import LanguageLearning

final class DomainTests:XCTestCase {
    func testEveryModuleCombinationAndEmptyPause() {
        for bits in 0..<16 {
            var preferences=Preferences()
            preferences.enabledModules=Skill.allCases.enumerated().compactMap { bits & (1 << $0.offset) != 0 ? $0.element : nil }
            XCTAssertEqual(preferences.paused,bits==0)
            XCTAssertEqual(Skill.ordered(Set(preferences.enabledModules)),preferences.enabledModules)
            if bits != 0 {
                let cycle=Cycle(id:"c",senseId:"s",requiredModules:preferences.enabledModules,preferenceRevision:2,policyVersion:"1.1.0",revision:0,state:"active")
                let original=cycle.requiredModules
                preferences.enabledModules=[]
                XCTAssertEqual(cycle.requiredModules,original)
                XCTAssertTrue(cycle.differs(from:preferences))
            }
        }
    }
    func testUnicodeSelectionRejectsSplitSurrogates() {
        let text="中😀e\u{301}文"
        XCTAssertNil(TextSpan.selection(in:text,range:NSRange(location:1,length:1)))
        let span=TextSpan.selection(in:text,range:NSRange(location:1,length:2))
        XCTAssertEqual(span?.text,"😀")
        XCTAssertTrue(span?.valid(in:text)==true)
        XCTAssertFalse(TextSpan(start:0,end:1,text:"wrong").valid(in:text))
    }
    func testReminderDisabledWhenNoModulesOrNoDueWork() {
        var preferences=Preferences();preferences.reminders=true
        XCTAssertNil(ReminderPolicy.nextDate(now:Date(),preferences:preferences,dueCount:0))
        preferences.enabledModules=[]
        XCTAssertNil(ReminderPolicy.nextDate(now:Date(),preferences:preferences,dueCount:5))
    }
    func testDisplayRoundingDoesNotMutateEvidence() {
        let score=ExactScore(numerator:9996,denominator:10000)
        XCTAssertEqual(score.display,"100.0%")
        XCTAssertNotEqual(score.numerator,score.denominator)
    }
}
