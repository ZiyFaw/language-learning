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
    func testAssessmentVersionsDecodeForLegacyAndCurrentEvidence() throws {
        let decoder=JSONDecoder()
        let legacy=try decoder.decode(SpeakingEvidenceWire.self,from:Data(#"{"opportunity_id":"o","sense_id":"s","outcome":"correct"}"#.utf8))
        XCTAssertNil(legacy.prompt_version);XCTAssertNil(legacy.pipeline_version)
        let current=try decoder.decode(SpeakingEvidenceWire.self,from:Data(#"{"opportunity_id":"o","sense_id":"s","outcome":"correct","prompt_version":"speaking-assessment-v1","pipeline_version":"assessment-pipeline-v1"}"#.utf8))
        XCTAssertEqual(current.prompt_version,"speaking-assessment-v1");XCTAssertEqual(current.pipeline_version,"assessment-pipeline-v1")
        let oldWriting=try decoder.decode(WritingEvidenceWire.self,from:Data(#"{"submission_id":"w","content_score":1,"usage_score":2,"feedback":"","model_version":"m"}"#.utf8))
        XCTAssertNil(oldWriting.pipeline_version)
        let newWriting=try decoder.decode(WritingEvidenceWire.self,from:Data(#"{"submission_id":"w","content_score":1,"usage_score":2,"feedback":"","model_version":"m","prompt_version":"assessment-v1","pipeline_version":"assessment-pipeline-v1"}"#.utf8))
        XCTAssertEqual(newWriting.prompt_version,"assessment-v1");XCTAssertEqual(newWriting.pipeline_version,"assessment-pipeline-v1")
    }
}
