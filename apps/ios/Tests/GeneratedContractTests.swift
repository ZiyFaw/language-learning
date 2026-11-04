import XCTest
@testable import LanguageLearning

final class GeneratedContractTests:XCTestCase {
    func testSharedModuleSelectionFixturesDecode() throws {
        let url=try XCTUnwrap(Bundle(for:Self.self).url(forResource:"module-selections",withExtension:"json"))
        struct Vector:Decodable { let preferences:PreferencesWire;let creates_cycle:Bool;let required_modules:[SkillWire];let score_scope:[SkillWire] }
        let vectors=try JSONDecoder().decode([Vector].self,from:Data(contentsOf:url))
        XCTAssertEqual(vectors.count,16)
        for vector in vectors {
            XCTAssertEqual(vector.preferences.enabled_modules,vector.required_modules)
            XCTAssertEqual(vector.creates_cycle,!vector.required_modules.isEmpty)
            XCTAssertEqual(vector.score_scope,vector.required_modules)
        }
    }
    func testCycleSnapshotNullableAnswersAndUnknownEnum() throws {
        let cycle=try JSONDecoder().decode(CycleWire.self,from:Data(#"{"id":"c","sense_id":"s","required_modules":["reading"],"preference_revision":3}"#.utf8))
        XCTAssertEqual(cycle.required_modules,[.reading])
        let answer=try JSONDecoder().decode(AnswerSubmitWire.self,from:Data(#"{"expected_revision":0,"answers":[null,1,0]}"#.utf8))
        XCTAssertNil(answer.answers[0]);XCTAssertEqual(answer.answers[1],1)
        let future=try JSONDecoder().decode(SkillWire.self,from:Data(#""future_skill""#.utf8))
        XCTAssertEqual(future,.unknown("future_skill"))
    }
}
