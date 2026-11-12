import SwiftUI
import UIKit

struct Notice:View {
    let text:String
    var symbol="info.circle"
    var body:some View { Label(text,systemImage:symbol).font(.callout).foregroundStyle(LearningTheme.secondary).padding(16).frame(maxWidth:.infinity,alignment:.leading).background(LearningTheme.soft,in:RoundedRectangle(cornerRadius:16)).accessibilityElement(children:.combine) }
}
struct AsyncButton:View {
    let title:String
    let action:() async -> Void
    @State private var running=false
    var body:some View {
        Button { running=true;Task { await action();running=false } } label: {
            HStack { if running { ProgressView() };Text(title) }.frame(minHeight:44)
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


/// Semantic colors resolve against the device appearance, including sheet presentations.
enum LearningTheme {
    static let background = adaptive(0xF7F8F5, 0x151B18)
    static let surface = adaptive(0xFFFFFF, 0x202823)
    static let ink = adaptive(0x202722, 0xF0F4EF)
    static let secondary = adaptive(0x626D65, 0xB2BEB5)
    static let accent = adaptive(0x28634B, 0xA2D5B7)
    static let soft = adaptive(0xEAF0E9, 0x2B382F)
    static let border = adaptive(0xD9E1D9, 0x49594D)

    private static func adaptive(_ light: UInt32, _ dark: UInt32) -> Color {
        Color(uiColor: UIColor { traits in
            let value = traits.userInterfaceStyle == .dark ? dark : light
            return UIColor(red: CGFloat((value >> 16) & 255) / 255,
                           green: CGFloat((value >> 8) & 255) / 255,
                           blue: CGFloat(value & 255) / 255, alpha: 1)
        })
    }
}

struct LearningScreen: ViewModifier {
    func body(content: Content) -> some View {
        content
            .scrollContentBackground(.hidden)
            .background(LearningTheme.background)
            .foregroundStyle(LearningTheme.ink)
            .tint(LearningTheme.accent)
            .listStyle(.insetGrouped)
            .environment(\.defaultMinListRowHeight, 52)
    }
}

extension View {
    func learningScreen() -> some View { modifier(LearningScreen()) }
    func learningCard() -> some View {
        padding(20).frame(maxWidth: .infinity, alignment: .leading)
            .background(LearningTheme.surface, in: RoundedRectangle(cornerRadius: 16))
            .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(LearningTheme.border, lineWidth: 0.5))
    }
}

struct PrimaryActionStyle: ButtonStyle {
    @Environment(\.isEnabled) private var enabled
    func makeBody(configuration: Configuration) -> some View {
        configuration.label.font(.headline)
            .frame(maxWidth: .infinity, minHeight: 44).padding(.vertical, 4).padding(.horizontal, 16)
            .foregroundStyle(LearningTheme.surface)
            .background(LearningTheme.accent, in: RoundedRectangle(cornerRadius: 12))
            .opacity(enabled ? (configuration.isPressed ? 0.8 : 1) : 0.45)
    }
}

struct SectionHeading: View {
    let title: String
    var detail: String? = nil
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title).font(.title3.bold()).accessibilityAddTraits(.isHeader)
            if let detail { Text(detail).font(.subheadline).foregroundStyle(LearningTheme.secondary) }
        }
    }
}

struct WordHeading: View {
    let form: String
    var pinyin: String = ""
    var meaning: String = ""
    @ScaledMetric(relativeTo: .largeTitle) private var size = 44
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(form).font(.system(size: size, weight: .medium)).fixedSize(horizontal: false, vertical: true)
            if !pinyin.isEmpty { Text(pinyin).font(.title3).foregroundStyle(LearningTheme.secondary) }
            if !meaning.isEmpty { Text(meaning).font(.body) }
        }.padding(.vertical, 8)
    }
}

struct WordRow: View {
    let form: String
    var pinyin: String = ""
    let meaning: String
    var body: some View {
        VStack(alignment: .leading, spacing: 5) {
            Text(form).font(.title2.weight(.medium)).foregroundStyle(LearningTheme.ink)
            if !pinyin.isEmpty { Text(pinyin).font(.subheadline).foregroundStyle(LearningTheme.secondary) }
            Text(meaning).font(.subheadline).foregroundStyle(LearningTheme.ink)
        }.padding(.vertical, 6)
    }
}

struct ExerciseHeading: View {
    let skill: Skill
    let detail: String
    var detailIdentifier = "exercise-detail"
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Label(skill.title, systemImage: skill.symbol).font(.subheadline.weight(.semibold)).foregroundStyle(LearningTheme.accent)
            Text(detail).font(.headline).accessibilityIdentifier(detailIdentifier)
        }.frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct AnswerLabel: View {
    let text: String
    let selected: Bool
    var body: some View {
        HStack(alignment: .top, spacing: 12) {
            Image(systemName: selected ? "checkmark.circle.fill" : "circle").foregroundStyle(LearningTheme.accent)
            Text(text).foregroundStyle(LearningTheme.ink).frame(maxWidth: .infinity, alignment: .leading)
        }.padding(14).frame(minHeight: 48)
            .background(selected ? LearningTheme.soft : LearningTheme.surface, in: RoundedRectangle(cornerRadius: 12))
            .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(selected ? LearningTheme.accent : LearningTheme.border, lineWidth: selected ? 1.5 : 0.5))
            .contentShape(Rectangle())
    }
}
