import SwiftUI

@main
struct TapLabSampleApp: App {
    var body: some Scene {
        WindowGroup { ContentView() }
    }
}

struct ContentView: View {
    var body: some View {
        NavigationStack {
            List {
                NavigationLink("Counter") { CounterView() }
                NavigationLink("Form") { FormView() }
                NavigationLink("About") {
                    Text("TapLab sample app v1.0").navigationTitle("About")
                }
            }
            .navigationTitle("TapLab Sample")
        }
    }
}

struct CounterView: View {
    @State private var count = 0
    var body: some View {
        VStack(spacing: 24) {
            Text("Count: \(count)").font(.largeTitle).accessibilityIdentifier("countLabel")
            Button("Add one") { count += 1 }.buttonStyle(.borderedProminent)
        }
        .navigationTitle("Counter")
    }
}

struct FormView: View {
    @State private var name = ""
    @State private var greeting = ""
    var body: some View {
        Form {
            TextField("Name", text: $name).accessibilityIdentifier("nameField")
            Button("Say hello") { greeting = "Hello, \(name)!" }
            if !greeting.isEmpty { Text(greeting) }
        }
        .navigationTitle("Form")
    }
}
