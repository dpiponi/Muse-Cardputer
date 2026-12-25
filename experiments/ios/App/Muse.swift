import SwiftUI
import AVKit

@main
struct MuseApp: App {
    var body: some Scene {
        WindowGroup { MusicBox() }
    }
}

struct AirPlay: UIViewRepresentable {
    func makeUIView(context: Context) -> AVRoutePickerView {
        let picker = AVRoutePickerView()
        picker.tintColor = .white
        picker.activeTintColor = .systemMint
        picker.prioritizesVideoDevices = false
        return picker
    }
    func updateUIView(_ view: AVRoutePickerView, context: Context) {}
}

@MainActor
final class Player: ObservableObject {
    let session = AVAudioSession.sharedInstance()
    let genres = (0..<genreCount()).map { String(cString: genreTitle($0)) }
    @Published var genre: Int32 = 0
    @Published var variant: Int32 = 0
    @Published var titles = [String]()
    @Published var seed: UInt32 = 0
    @Published var details = ""
    @Published var fx = ""
    @Published var playing = false
    @Published var failure: String?
    @Published var volume: Float = 0.5 {
        didSet { check(gainMuse(volume)) }
    }
    @Published var bass = 10.0 {
        didSet { mixBass(Int32(bass)) }
    }
    private var interrupted = false

    init() { choose(0, 0) }

    func choose(_ index: Int32, _ generator: Int32) {
        if genre != index || titles.isEmpty {
            titles = (0..<Int32(3)).map { String(cString: scoreTitle(index, $0)) }
        }
        genre = index
        variant = generator
        let fresh = UInt32.random(in: .min ... .max)
        seed = fresh == seed ? fresh &+ 1 : fresh
        if !playing { closeMuse() }
        selectScore(genre, variant, seed)
        details = String(cString: songDetails())
        fx = String(cString: fxTitle())
    }

    func check(_ status: Int32) {
        guard status != 0 else { return }
        closeMuse()
        playing = false
        failure = "Audio error \(status). Check the output and tap Play to retry."
        try? session.setActive(false, options: .notifyOthersOnDeactivation)
    }

    func play() {
        interrupted = false
        do {
            try session.setCategory(.playback, mode: .default)
            try session.setActive(true)
            playing = true
            check(playMuse(volume))
        } catch { failure = error.localizedDescription }
    }

    func pause() {
        interrupted = false
        playing = false
        check(pauseMuse())
        try? session.setActive(false, options: .notifyOthersOnDeactivation)
    }

    func interruption(_ note: Notification) {
        guard let type = note.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt else { return }
        if type == AVAudioSession.InterruptionType.began.rawValue {
            interrupted = playing
            playing = false
            check(pauseMuse())
        } else {
            let flags = note.userInfo?[AVAudioSessionInterruptionOptionKey] as? UInt ?? 0
            if interrupted && AVAudioSession.InterruptionOptions(rawValue: flags).contains(.shouldResume) {
                play()
            }
            interrupted = false
        }
    }
}

struct MusicBox: View {
    @StateObject private var box = Player()
    private let ink = Color(red: 0.045, green: 0.055, blue: 0.11)

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                HStack {
                    Text("MUSE").font(.title.bold()).tracking(6)
                    Spacer()
                    Text("AirPlay").font(.caption)
                    AirPlay().frame(width: 48, height: 48)
                }
                Menu {
                    ForEach(box.genres.indices, id: \.self) { i in
                        Button(box.genres[i]) { box.choose(Int32(i), .random(in: 0...2)) }
                    }
                } label: {
                    HStack {
                        Text(box.genres[Int(box.genre)]).font(.largeTitle.bold())
                        Spacer()
                        Image(systemName: "chevron.up.chevron.down")
                    }.frame(minHeight: 48)
                }
                VStack(spacing: 4) {
                    ForEach(box.titles.indices, id: \.self) { i in
                        let selected = Int(box.variant) == i
                        Button {
                            box.choose(box.genre, Int32(i))
                        } label: {
                            HStack {
                                Text("0\(i+1)").font(.caption.monospaced())
                                Text(box.titles[i]).font(.headline)
                                Spacer()
                                if selected { Image(systemName: "waveform") }
                            }
                            .padding(.horizontal).frame(minHeight: 52)
                            .foregroundStyle(selected ? ink : Color.white)
                            .background(selected ? Color.mint : .white.opacity(0.06),
                                        in: RoundedRectangle(cornerRadius: 12))
                        }.accessibilityAddTraits(selected ? .isSelected : [])
                    }
                }
                Text(box.details).font(.subheadline).lineSpacing(6)
                HStack {
                    Button { box.playing ? box.pause() : box.play() } label: {
                        Image(systemName: box.playing ? "pause.fill" : "play.fill")
                            .font(.title).frame(width: 76, height: 76)
                            .foregroundStyle(ink).background(.mint, in: Circle())
                    }.accessibilityLabel(box.playing ? "Pause" : "Play")
                    Spacer()
                    VStack {
                        Button { box.choose(box.genre, box.variant) } label: {
                            Label("New seed", systemImage: "dice").frame(minHeight: 44)
                        }.buttonStyle(.bordered)
                        Text("Seed \(String(box.seed))").font(.caption.monospacedDigit())
                    }
                }
                Divider()
                LabeledContent("Volume") {
                    Slider(value: $box.volume).accessibilityLabel("Volume")
                }
                LabeledContent("Bass  \(Int(box.bass * 10))%") {
                    Slider(value: $box.bass, in: 0...15, step: 1)
                        .accessibilityLabel("Bass").accessibilityValue("\(Int(box.bass * 10)) percent")
                }
                Button {
                    toggleFX()
                    box.fx = String(cString: fxTitle())
                } label: {
                    HStack { Text("Effects"); Spacer(); Text(box.fx) }.frame(minHeight: 44)
                }.buttonStyle(.bordered).disabled(fxAvailable() == 0)
            }.padding(24).frame(maxWidth: 570)
        }
        .frame(maxWidth: .infinity)
        .background(LinearGradient(colors: [Color.indigo.opacity(0.32), ink], startPoint: .topLeading,
                                   endPoint: .bottomTrailing).background(ink).ignoresSafeArea())
        .preferredColorScheme(.dark).tint(.mint)
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.interruptionNotification),
                   perform: box.interruption)
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.routeChangeNotification)) { note in
            if let reason = note.userInfo?[AVAudioSessionRouteChangeReasonKey] as? UInt,
               reason == AVAudioSession.RouteChangeReason.oldDeviceUnavailable.rawValue {
                box.pause()
            }
        }
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.mediaServicesWereResetNotification)) { _ in
            closeMuse()
            box.pause()
        }
        .onReceive(Timer.publish(every: 1, on: .main, in: .common).autoconnect()) { _ in
            if box.playing { box.check(museOutputError()) }
        }
        .alert("Playback stopped", isPresented: Binding(get: { box.failure != nil },
               set: { if !$0 { box.failure = nil } })) { Button("OK") {} }
            message: { Text(box.failure ?? "") }
    }
}
