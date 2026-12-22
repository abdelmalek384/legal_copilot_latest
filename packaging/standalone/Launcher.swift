import AppKit

final class Launcher: NSObject, NSApplicationDelegate {
    private let child = Process()
    private var quitting = false

    func applicationDidFinishLaunching(_ notification: Notification) {
        let menu = NSMenu()
        let appItem = NSMenuItem()
        let submenu = NSMenu()
        submenu.addItem(withTitle: "Quit Legal Copilot", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        appItem.submenu = submenu
        menu.addItem(appItem)
        NSApp.mainMenu = menu
        child.executableURL = Bundle.main.resourceURL!.appendingPathComponent("server/LegalCopilot")
        child.terminationHandler = { proc in
            DispatchQueue.main.async {
                if self.quitting {
                    NSApp.reply(toApplicationShouldTerminate: true)
                } else {
                    if proc.terminationStatus != 0 { self.warn() }
                    NSApp.terminate(nil)
                }
            }
        }
        do { try child.run() } catch { warn(); NSApp.terminate(nil) }
    }

    private func warn() {
        let alert = NSAlert()
        alert.messageText = "تعذّر تشغيل المكتب المحلي"
        alert.informativeText = "Keep the office folder and recovery file intact. Check the installation before trying again."
        alert.runModal()
    }

    func applicationShouldTerminate(_ sender: NSApplication) -> NSApplication.TerminateReply {
        if !child.isRunning { return .terminateNow }
        quitting = true
        child.terminate()
        return .terminateLater
    }
}

let launcher = Launcher()
let application = NSApplication.shared
application.setActivationPolicy(.regular)
application.delegate = launcher
application.run()
