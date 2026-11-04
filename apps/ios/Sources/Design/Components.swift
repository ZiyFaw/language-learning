import SwiftUI
import UIKit

struct Notice:View {
    let text:String
    var symbol="info.circle"
    var body:some View { Label(text,systemImage:symbol).font(.callout).padding().frame(maxWidth:.infinity,alignment:.leading).background(.quaternary,in:RoundedRectangle(cornerRadius:12)).accessibilityElement(children:.combine) }
}
struct AsyncButton:View {
    let title:String
    let action:() async -> Void
    @State private var running=false
    var body:some View {
        Button { running=true;Task { await action();running=false } } label: {
            HStack { if running { ProgressView() };Text(title) }.frame(minHeight:32)
        }.disabled(running)
    }
}
struct SelectableText:UIViewRepresentable {
    let text:String
    @Binding var span:TextSpan?
    func makeUIView(context:Context) -> UITextView {
        let view=UITextView();view.isEditable=false;view.isSelectable=true;view.isScrollEnabled=false;view.delegate=context.coordinator
        view.adjustsFontForContentSizeCategory=true;view.font=UIFont.preferredFont(forTextStyle:.body);view.backgroundColor = .clear
        view.accessibilityLabel="Passage. Select a word or use the word list below."
        view.setContentCompressionResistancePriority(.defaultLow,for:.horizontal)
        return view
    }
    func updateUIView(_ view:UITextView,context:Context) { if view.text != text { view.text=text };context.coordinator.parent=self }
    func makeCoordinator() -> Coordinator { Coordinator(self) }
    final class Coordinator:NSObject,UITextViewDelegate {
        var parent:SelectableText
        init(_ parent:SelectableText) { self.parent=parent }
        func textViewDidChangeSelection(_ textView:UITextView) { parent.span=TextSpan.selection(in:parent.text,range:textView.selectedRange) }
    }
    func sizeThatFits(_ proposal:ProposedViewSize,uiView:UITextView,context:Context) -> CGSize? {
        guard let width=proposal.width else { return nil };return uiView.sizeThatFits(CGSize(width:width,height:.greatestFiniteMagnitude))
    }
}
struct JSONDetails:View {
    let value:JSON
    var body:some View {
        VStack(alignment:.leading,spacing:10) {
            ForEach(value.object.keys.sorted(),id:\.self) { key in
                if let text=value[key].string { LabeledContent(key.replacingOccurrences(of:"_",with:" ").capitalized,value:text) }
                else if let number=value[key].int { LabeledContent(key.replacingOccurrences(of:"_",with:" ").capitalized,value:String(number)) }
            }
        }.textSelection(.enabled)
    }
}
