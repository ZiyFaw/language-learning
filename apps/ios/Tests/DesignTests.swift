import XCTest
import SwiftUI
import UIKit
@testable import LanguageLearning

final class DesignTests: XCTestCase {
    func testTextAndActionColorsHaveAccessibleContrastInBothAppearances() {
        for appearance in [UIUserInterfaceStyle.light, .dark] {
            let traits = UITraitCollection(userInterfaceStyle: appearance)
            for background in [LearningTheme.background, LearningTheme.surface, LearningTheme.soft] {
                for foreground in [LearningTheme.ink, LearningTheme.secondary, LearningTheme.accent] {
                    XCTAssertGreaterThanOrEqual(contrast(foreground, background, traits), 4.5)
                }
            }
            XCTAssertGreaterThanOrEqual(contrast(LearningTheme.surface, LearningTheme.accent, traits), 4.5)
        }
    }

    private func contrast(_ first: Color, _ second: Color, _ traits: UITraitCollection) -> Double {
        let a = luminance(UIColor(first).resolvedColor(with: traits))
        let b = luminance(UIColor(second).resolvedColor(with: traits))
        return (max(a, b) + 0.05) / (min(a, b) + 0.05)
    }

    private func luminance(_ color: UIColor) -> Double {
        var red: CGFloat = 0, green: CGFloat = 0, blue: CGFloat = 0, alpha: CGFloat = 0
        XCTAssertTrue(color.getRed(&red, green: &green, blue: &blue, alpha: &alpha))
        func linear(_ value: CGFloat) -> Double {
            let v = Double(value)
            return v <= 0.04045 ? v / 12.92 : pow((v + 0.055) / 1.055, 2.4)
        }
        return 0.2126 * linear(red) + 0.7152 * linear(green) + 0.0722 * linear(blue)
    }
}
