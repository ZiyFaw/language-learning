import SwiftUI

struct DiagnosticScreen:View {
    @EnvironmentObject var model:AppModel
    @State private var diagnostic=JSON.null
    @State private var index=0
    @State private var answers=[Int?](repeating:nil,count:3)
    @State private var text=""
    @State private var estimate=JSON.null
    @State private var played=false
    var assets:[ContentAsset] { diagnostic["assets"].array.compactMap { try? $0.decode(ContentAsset.self) } }
    var body:some View {
        Form {
            Section { Text("A short starting check recommends practice. It does not grant mastery, including in disabled skills.") }
            if diagnostic == .null {
                AsyncButton(title:"Start optional diagnostic") { await model.perform { diagnostic=try await model.api.mutate("/v1/diagnostic",body:.object(["self_report":.string("returning")])) } }
            } else if assets.indices.contains(index) {
                let asset=assets[index]
                Section("\(asset.skill.title) check") {
                    if asset.demo { Notice(text:"Development material · not a reviewed proficiency diagnostic") }
                    if asset.skill == .listening {
                        AsyncButton(title:"Listen") { await model.perform {
                            guard let audio=asset.audioKey else { throw APIProblem(code:"audio_unavailable",message:"Reviewed diagnostic audio is unavailable. Skip this check without changing mastery.",retryable:false,status:0) }
                            try model.audio.play(try await model.api.fetchMedia(audio));played=true
                        } }
                    } else { Text(asset.text) }
                    if asset.skill == .reading || (asset.skill == .listening && played) {
                        ForEach(Array(asset.questions.enumerated()),id:\.element.id) { questionIndex,question in
                            Picker(question.prompt,selection:Binding(get:{answers[questionIndex] ?? -1},set:{answers[questionIndex]=$0})) {
                                Text("Select an answer").tag(-1)
                                ForEach(Array(question.options.enumerated()),id:\.offset) { option,value in Text(value).tag(option) }
                            }
                        }
                        AsyncButton(title:"Check response") { await submit(asset:asset) }
                    } else if asset.skill == .writing {
                        TextEditor(text:$text).frame(minHeight:150).accessibilityLabel("Diagnostic writing response")
                        AsyncButton(title:"Check writing") { await submit(asset:asset) }.disabled(text.isEmpty || !model.preferences.aiConsent)
                    } else if asset.skill == .speaking { Text("Use a guided speaking cycle for an attributable voice assessment. This optional starting check can be skipped.") }
                    Button("Skip this check") { index+=1;answers=[nil,nil,nil];text="";played=false }
                }
            } else { Section { Notice(text:"Starting check finished. Recommendations are estimates, not mastery.");JSONDetails(value:estimate) } }
        }.navigationTitle("Starting check").onDisappear { model.audio.stopAll() }
    }
    func submit(asset:ContentAsset) async {
        guard let id=diagnostic["id"].string else { return }
        await model.perform {
            let body:JSON = .object(["asset_id":.string(asset.id),"answers":asset.skill == .writing ? .null : .array(answers.map { $0.map { .number(Double($0)) } ?? .null }),"text":asset.skill == .writing ? .string(text) : .null])
            estimate=try await model.api.mutate("/v1/diagnostic/\(id)/responses",body:body)
            index+=1;answers=[nil,nil,nil];text="";played=false
        }
    }
}
