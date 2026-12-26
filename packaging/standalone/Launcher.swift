import AppKit
import ServiceManagement

final class Launcher: NSObject, NSApplicationDelegate {
    private let child = Process()
    private var quitting = false

    func applicationDidFinishLaunching(_ notification: Notification) {
        let menu = NSMenu()
        let appItem = NSMenuItem()
        let submenu = NSMenu()
        if #available(macOS 13.0, *) {
            let item = submenu.addItem(withTitle: "Open app and browser at login • الفتح عند تسجيل الدخول",
                                       action: #selector(toggleStartup(_:)), keyEquivalent: "")
            item.target = self
            item.state = SMAppService.mainApp.status == .enabled ? .on : .off
        }
        submenu.addItem(withTitle: "Quit Legal for Today", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        appItem.submenu = submenu
        menu.addItem(appItem)
        NSApp.mainMenu = menu
        child.executableURL = Bundle.main.resourceURL!.appendingPathComponent("server/LegalCopilot")
        if NSEvent.modifierFlags.contains(.option) {
            child.arguments = ["--recover"]
        }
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

    @available(macOS 13.0, *)
    @objc private func toggleStartup(_ item: NSMenuItem) {
        let service = SMAppService.mainApp
        do {
            if service.status == .enabled {
                try service.unregister()
            } else {
                try service.register()
                if service.status == .requiresApproval { SMAppService.openSystemSettingsLoginItems() }
            }
            item.state = service.status == .enabled ? .on : .off
        } catch {
            SMAppService.openSystemSettingsLoginItems()
        }
    }

    private func warn() {
        let alert = NSAlert()
        alert.messageText = "تعذّر تشغيل المكتب المحلي"
        alert.informativeText = "Startup failed. Hold Option while opening for recovery. اضغط مطولاً على Option عند الفتح للاسترداد."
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
