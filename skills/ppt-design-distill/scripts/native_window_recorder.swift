import Foundation
import AppKit
import ScreenCaptureKit
import CoreGraphics
import AVFoundation
import ImageIO
import UniformTypeIdentifiers
import Darwin
import CryptoKit

// Native capture implementation. Keep queueDepth=8: a shallower pool stalled
// H.264 recording after four frames in the validated macOS configuration.
// Build through record_window.py into an external task directory.
#if arch(arm64)
let recorderArchitecture = "arm64"
#elseif arch(x86_64)
let recorderArchitecture = "x86_64"
#else
let recorderArchitecture = "unsupported"
#endif

struct Failure: Error, CustomStringConvertible {
    let message: String
    var description: String { message }
}
func emit(_ object: [String: Any]) {
    if let data = try? JSONSerialization.data(withJSONObject: object, options: [.sortedKeys]) {
        FileHandle.standardOutput.write(data + Data([10]))
    }
}
func rectJSON(_ r: CGRect) -> [String: Double] {
    ["x":r.origin.x,"y":r.origin.y,"width":r.width,"height":r.height]
}
func errorJSON(_ e: Error) -> [String: Any] {
    let n=e as NSError
    return ["description":String(describing:e),"domain":n.domain,"code":n.code]
}
func saveJSON(_ object: [String:Any], _ url: URL) throws {
    let data=try JSONSerialization.data(withJSONObject:object,options:[.prettyPrinted,.sortedKeys])
    try data.write(to:url,options:.atomic)
}
func sha256File(_ url:URL) throws ->String {
    let handle=try FileHandle(forReadingFrom:url);defer{try? handle.close()}
    var digest=SHA256()
    while let chunk=try handle.read(upToCount:1_048_576),!chunk.isEmpty {digest.update(data:chunk)}
    return digest.finalize().map{String(format:"%02x",$0)}.joined()
}
struct Options {
    let command:String
    var values:[String:String]=[:]
    init(_ args:[String]) throws {
        guard let first=args.first,["probe","list","record","help"].contains(first) else { throw Failure(message:"Expected probe, list, record or help") }
        command=first
        var i=1
        let known:Set<String>=["--bundle","--title","--window-id","--crop","--duration","--fps","--out","--scale"]
        while i<args.count {
            let key=args[i]
            if key=="--whole-window-preview" {guard values[key]==nil else {throw Failure(message:"Duplicate --whole-window-preview")};values[key]="true";i+=1;continue}
            guard known.contains(key),i+1<args.count,!args[i+1].hasPrefix("--"),values[key]==nil else {throw Failure(message:"Unknown, duplicate or missing-value argument: \(key)")}
            values[key]=args[i+1];i+=2
        }
        if command=="probe" || command=="help" {guard values.isEmpty else {throw Failure(message:"\(command) accepts no options")};return}
        guard let bundle=values["--bundle"],!bundle.isEmpty else {throw Failure(message:"--bundle is required; unfiltered application-title enumeration is disabled")}
        if let id=values["--window-id"],UInt32(id)==nil {throw Failure(message:"--window-id must be a UInt32")}
        if command=="list" {guard Set(values.keys).isSubset(of:["--bundle","--title","--window-id"]) else {throw Failure(message:"list accepts only --bundle, --title, --window-id")};return}
        guard values["--title"] != nil || values["--window-id"] != nil else {throw Failure(message:"record requires exact --title or --window-id in addition to --bundle")}
        for key in ["--duration","--out"] {guard values[key] != nil else {throw Failure(message:"record requires \(key); no full-window or full-display fallback")}}
        guard (values["--crop"] != nil) != (values["--whole-window-preview"] != nil) else {throw Failure(message:"Specify exactly one of --crop or explicit --whole-window-preview; never a fallback")}
        if values["--crop"] != nil {_ = try crop()}
        guard let duration=Double(values["--duration"]!),duration.isFinite,duration>0,duration<=600 else {throw Failure(message:"--duration must be finite, >0 and <=600 seconds")}
        if values["--whole-window-preview"] != nil,duration>2 {throw Failure(message:"--whole-window-preview is calibration-only and limited to 2 seconds")}
        guard let fps=Int(values["--fps"] ?? "30"),(1...60).contains(fps) else {throw Failure(message:"--fps must be integer 1...60")}
        if let scale=values["--scale"] {guard let n=Double(scale),n.isFinite,n>0,n<=4 else {throw Failure(message:"--scale must be >0 and <=4")}}
        guard output.pathExtension.lowercased()=="mp4" else {throw Failure(message:"--out must end in .mp4")}
        guard !FileManager.default.fileExists(atPath:output.path),!FileManager.default.fileExists(atPath:receipt.path),!FileManager.default.fileExists(atPath:preview.path) else {throw Failure(message:"Output, receipt or first-frame path already exists; refusing overwrite")}
        var isDir:ObjCBool=false
        guard FileManager.default.fileExists(atPath:output.deletingLastPathComponent().path,isDirectory:&isDir),isDir.boolValue else {throw Failure(message:"Output parent directory must already exist")}
    }
    func crop() throws -> CGRect {
        let parts=(values["--crop"] ?? "").split(separator:",",omittingEmptySubsequences:false).map{Double($0)}
        guard parts.count==4,parts.allSatisfy({$0 != nil && $0!.isFinite}) else {throw Failure(message:"--crop requires finite x,y,width,height in window-local points")}
        let n=parts.map{$0!}
        guard n[0]>=0,n[1]>=0,n[2]>0,n[3]>0 else {throw Failure(message:"Crop origin must be nonnegative and size positive")}
        return CGRect(x:n[0],y:n[1],width:n[2],height:n[3])
    }
    var output:URL {URL(fileURLWithPath:values["--out"] ?? "unused.mp4").standardizedFileURL}
    var receipt:URL {output.appendingPathExtension("receipt.json")}
    var preview:URL {output.deletingPathExtension().appendingPathExtension("first-frame.png")}
}
final class SignalLatch:@unchecked Sendable {
    private let lock=NSLock()
    private var number:Int32?
    private var sources:[DispatchSourceSignal]=[]
    init() {
        for sig in [SIGINT,SIGTERM] {
            signal(sig,SIG_IGN)
            let source=DispatchSource.makeSignalSource(signal:sig,queue:.global())
            source.setEventHandler { [weak self] in
                guard let self=self else {return}
                self.lock.lock();if self.number==nil {self.number=sig};self.lock.unlock()
                emit(["event":"stop-requested","signal":sig,"policy":"stopCapture and wait for file finalization; no immediate successful completion claim"])
            }
            source.resume();sources.append(source)
        }
    }
    var requested:Int32? {lock.lock();defer{lock.unlock()};return number}
    func requireNotCancelled(_ phase:String) throws {
        if let sig=requested {throw Failure(message:"CANCELLED_BEFORE_CAPTURE: signal \(sig), phase \(phase); no capture started")}
    }
}
@available(macOS 15.0, *)
final class RecordingDelegate:NSObject,SCRecordingOutputDelegate,SCStreamDelegate,@unchecked Sendable {
    private let lock=NSLock()
    private var started=false,finished=false
    private var failure:Error?
    private var events:[[String:Any]]=[]
    func mark(_ name:String,_ error:Error?=nil) {
        lock.lock()
        if name=="recording-started" {started=true}
        if name=="recording-finished" {finished=true}
        if let error=error {failure=error}
        var event:[String:Any]=["event":name,"utc":ISO8601DateFormatter().string(from:Date())]
        if let error=error {event["error"]=errorJSON(error)}
        events.append(event);lock.unlock();emit(event)
    }
    func recordingOutputDidStartRecording(_ recordingOutput:SCRecordingOutput){mark("recording-started")}
    func recordingOutputDidFinishRecording(_ recordingOutput:SCRecordingOutput){mark("recording-finished")}
    func recordingOutput(_ recordingOutput:SCRecordingOutput,didFailWithError error:Error){mark("recording-error",error)}
    func stream(_ stream:SCStream,didStopWithError error:Error){mark("stream-error",error)}
    func snapshot()->(Bool,Bool,Error?,[[String:Any]]) {lock.lock();defer{lock.unlock()};return(started,finished,failure,events)}
    func wait(forFinish:Bool,seconds:Double,signals:SignalLatch?=nil) async throws {
        let until=Date().addingTimeInterval(seconds)
        while Date()<until {if !forFinish,signals?.requested != nil {return};let s=snapshot();if let e=s.2 {throw e};if forFinish ? s.1:s.0 {return};try await Task.sleep(nanoseconds:50_000_000)}
        throw Failure(message:forFinish ? "Timed out waiting for finalized recording (10s)":"Timed out waiting for recording start (10s)")
    }
}
@available(macOS 15.0, *)
final class ScreenSampleObserver:NSObject,SCStreamOutput,@unchecked Sendable {
    private let lock=NSLock()
    private var total=0,invalid=0,imageBuffers=0
    private var counts:[String:Int]=[:]
    private var firstPTS:[String:Double]=[:],lastPTS:[String:Double]=[:]
    private var firstArrival:Double?,lastArrival:Double?,lastReport:Double=0
    func stream(_ stream:SCStream,didOutputSampleBuffer sampleBuffer:CMSampleBuffer,of type:SCStreamOutputType) {
        guard type == .screen else {return}
        // The buffer and its IOSurface never escape this synchronous callback.
        // Only scalar metadata is copied. No async task or retained sample array.
        autoreleasepool {
            let valid=CMSampleBufferIsValid(sampleBuffer)
            let attachments=CMSampleBufferGetSampleAttachmentsArray(sampleBuffer,createIfNecessary:false) as? [[SCStreamFrameInfo:Any]]
            let raw=(attachments?.first?[.status] as? NSNumber)?.intValue
            let name:String
            switch raw {
            case SCFrameStatus.complete.rawValue:name="complete"
            case SCFrameStatus.idle.rawValue:name="idle"
            case SCFrameStatus.blank.rawValue:name="blank"
            case SCFrameStatus.suspended.rawValue:name="suspended"
            case SCFrameStatus.started.rawValue:name="started"
            case SCFrameStatus.stopped.rawValue:name="stopped"
            default:name="unknown"
            }
            let pts=CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(sampleBuffer))
            let hasImage=CMSampleBufferGetImageBuffer(sampleBuffer) != nil
            let clock=ProcessInfo.processInfo.systemUptime
            lock.lock();total+=1;if !valid {invalid+=1};if hasImage {imageBuffers+=1};counts[name,default:0]+=1
            if firstArrival==nil {firstArrival=clock};lastArrival=clock
            if pts.isFinite {if firstPTS["all"]==nil {firstPTS["all"]=pts};lastPTS["all"]=pts;if firstPTS[name]==nil {firstPTS[name]=pts};lastPTS[name]=pts}
            let report=clock-lastReport>=2;if report {lastReport=clock};lock.unlock()
            if report {emit(["event":"screen-sample-progress","statistics":snapshot()])}
        }
    }
    func snapshot()->[String:Any] {
        lock.lock();defer{lock.unlock()}
        var spans:[String:Double]=[:];for (key,start) in firstPTS {if let end=lastPTS[key] {spans[key]=end-start}}
        return ["total_callbacks":total,"invalid_samples":invalid,"samples_with_image_buffer":imageBuffers,"status_counts":counts,"first_pts_seconds":firstPTS,"last_pts_seconds":lastPTS,"pts_span_seconds":spans,"arrival_span_seconds":(lastArrival ?? 0)-(firstArrival ?? 0),"retention_policy":"callback-scoped only; no CMSampleBuffer or IOSurface retained","semantics":"complete = new generated frame; idle = no display change; stream callbacks are not proof of encoded MP4 frame coverage"]
    }
}

func scanWrittenVideoSamples(asset:AVAsset,track:AVAssetTrack) throws ->[String:Any] {
    let reader=try AVAssetReader(asset:asset)
    let output=AVAssetReaderTrackOutput(track:track,outputSettings:nil)
    output.alwaysCopiesSampleData=false
    guard reader.canAdd(output) else {throw Failure(message:"Cannot inspect written video sample track")}
    reader.add(output)
    guard reader.startReading() else {throw reader.error ?? Failure(message:"Written sample reader did not start")}
    var buffers=0,samples=0,markers=0
    var firstPTS:Double?,lastPTS:Double?,lastDuration:Double?,firstReadPTS:Double?,lastReadPTS:Double?
    while autoreleasepool(invoking: { () ->Bool in
        guard let buffer=output.copyNextSampleBuffer() else {return false}
        let count=CMSampleBufferGetNumSamples(buffer)
        guard count>0 else {markers+=1;return true}
        buffers+=1;samples+=count
        let first=CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(buffer))
        if first.isFinite {if firstReadPTS==nil {firstReadPTS=first};firstPTS=min(firstPTS ?? first,first)}
        var timing=CMSampleTimingInfo(duration:.invalid,presentationTimeStamp:.invalid,decodeTimeStamp:.invalid)
        if CMSampleBufferGetSampleTimingInfo(buffer,at:count-1,timingInfoOut:&timing)==noErr {
            let last=CMTimeGetSeconds(timing.presentationTimeStamp),length=CMTimeGetSeconds(timing.duration)
            if last.isFinite {lastReadPTS=last;if lastPTS==nil || last>=lastPTS! {lastPTS=last;if length.isFinite {lastDuration=length}}}
        } else if first.isFinite {lastReadPTS=first;lastPTS=max(lastPTS ?? first,first)}
        return true
    }) {}
    guard reader.status == .completed else {throw reader.error ?? Failure(message:"Written sample reader did not complete")}
    return ["method":"AVAssetReaderTrackOutput(outputSettings:nil): demuxed stored samples, not full-frame decode","sample_buffer_count":buffers,"video_sample_count":samples,"marker_buffer_count":markers,"read_order_first_pts_seconds":firstReadPTS.map{$0 as Any} ?? NSNull(),"read_order_last_pts_seconds":lastReadPTS.map{$0 as Any} ?? NSNull(),"pts_order_note":"first/last denote timestamp min/max; read-order fields are separate because H264 B-frames reorder presentation","first_pts_seconds":firstPTS.map{$0 as Any} ?? NSNull(),"last_pts_seconds":lastPTS.map{$0 as Any} ?? NSNull(),"pts_span_seconds":(firstPTS != nil && lastPTS != nil) ? lastPTS!-firstPTS! : NSNull(),"last_sample_duration_seconds":lastDuration.map{$0 as Any} ?? NSNull(),"reader_status":"completed"]
}

@MainActor
func captureIsMainThread()->Bool {Thread.isMainThread}

@available(macOS 15.0, *)
@MainActor
func windowJSON(_ w:SCWindow)->[String:Any] {
    // Listing does not need SCContentFilter; only record constructs the single
    // selected filter, after AppKit initializes WindowServer on MainActor.
    return ["window_id":w.windowID,"bundle":w.owningApplication?.bundleIdentifier ?? "","title":w.title ?? "","window_frame_points_global":rectJSON(w.frame),"is_on_screen":w.isOnScreen,"is_active":w.isActive]
}
@available(macOS 15.0, *)
@MainActor
func windows(_ o:Options) async throws ->[SCWindow] {
    guard CGPreflightScreenCaptureAccess() else {throw Failure(message:"SCREEN_RECORDING_PERMISSION_NOT_GRANTED: preflight=false. No request prompt, capture or TCC bypass attempted; grant this executable/host access through macOS if authorized, then rerun.")}
    let content=try await SCShareableContent.excludingDesktopWindows(true,onScreenWindowsOnly:false)
    return content.windows.filter {w in
        w.owningApplication?.bundleIdentifier==o.values["--bundle"] &&
        (o.values["--title"]==nil || w.title==o.values["--title"]) &&
        (o.values["--window-id"]==nil || w.windowID==UInt32(o.values["--window-id"]!))
    }
}
@available(macOS 15.0, *)
@MainActor
func run(_ o:Options,_ signals:SignalLatch) async throws {
    if o.command=="help" {emit(["usage":["probe","list --bundle com.google.Chrome [--title EXACT_TITLE | --window-id ID]","record --bundle com.google.Chrome --title EXACT_TITLE --crop x,y,w,h --duration 2 --fps 30 --out /absolute/path/preview.mp4 [--scale N]","record --bundle com.google.Chrome --window-id ID --whole-window-preview --duration 2 --fps 30 --out /absolute/path/window-baseline.mp4"],"crop_contract":"Window-local points, origin at the selected independent-window content top-left; provisional until preview verified. Never pass browser CSS coordinates without toolbar/zoom conversion.","privacy":"No display capture, audio, microphone, cookies or UI automation. Exact unique selection; no overwrite or implicit full-window fallback. Explicit --whole-window-preview limited to 2 seconds for calibration."]);return}
    if o.command=="probe" {emit(["os":ProcessInfo.processInfo.operatingSystemVersionString,"screen_capture_kit":true,"sc_recording_output":true,"screen_recording_preflight":CGPreflightScreenCaptureAccess(),"permission_prompt_requested":false,"architecture":recorderArchitecture,"capture_attempted":false]);return}
    // NSApplication.shared establishes the WindowServer connection; no window,
    // menu bar, Dock presence or external application activation is requested.
    guard captureIsMainThread() else {throw Failure(message:"MAIN_THREAD_REQUIRED: AppKit initialization was not on main thread")}
    let app=NSApplication.shared
    // This setter can return false for an already-prohibited CLI process.
    // NSApplication.shared is the connection initialization; observe policy
    // rather than treating a setter return as a WindowServer failure.
    let policySetterReturned=app.setActivationPolicy(.prohibited)
    let policyRaw=app.activationPolicy().rawValue
    let policyName=app.activationPolicy() == .prohibited ? "prohibited" : app.activationPolicy() == .accessory ? "accessory" : app.activationPolicy() == .regular ? "regular" : "unknown"
    let bootstrap:[String:Any]=["requested_activation_policy":"prohibited","setter_returned":policySetterReturned,"actual_activation_policy":policyName,"actual_policy_raw":policyRaw,"main_thread":captureIsMainThread()]
    let matches=try await windows(o)
    try signals.requireNotCancelled("after-window-enumeration")
    guard captureIsMainThread() else {throw Failure(message:"MAIN_THREAD_REQUIRED: resumed window processing was not on main thread")}
    if o.command=="list" {emit(["requested_bundle":o.values["--bundle"]!,"match_count":matches.count,"appkit_initialized":true,"appkit_bootstrap":bootstrap,"main_thread":captureIsMainThread(),"windows":matches.map(windowJSON)]);return}
    guard matches.count==1 else {throw Failure(message:"EXACT_WINDOW_REQUIRED: \(matches.count) matching windows; specify a unique exact title/window ID. No capture fallback.")}
    let window=matches[0],filter=SCContentFilter(desktopIndependentWindow:window)
    let wholePreview=o.values["--whole-window-preview"] != nil
    let crop=wholePreview ? CGRect(origin:.zero,size:filter.contentRect.size) : try o.crop()
    let localBounds=CGRect(origin:.zero,size:filter.contentRect.size)
    guard localBounds.contains(crop) else {throw Failure(message:"CROP_OUT_OF_BOUNDS: requested \(crop), local content bounds \(localBounds); refusing fallback or clipping")}
    let scale=Double(o.values["--scale"] ?? "") ?? Double(filter.pointPixelScale)
    guard scale.isFinite,scale>0 else {throw Failure(message:"Invalid filter pointPixelScale")}
    let width=Int(ceil(crop.width*scale/2))*2,height=Int(ceil(crop.height*scale/2))*2
    guard width>=2,height>=2,width<=7680,height<=7680 else {throw Failure(message:"Output dimensions exceed prototype bounds 2...7680 pixels")}
    let fps=Int(o.values["--fps"] ?? "30")!,duration=Double(o.values["--duration"]!)!
    let cfg=SCStreamConfiguration()
    if !wholePreview {cfg.sourceRect=crop};cfg.width=width;cfg.height=height
    cfg.minimumFrameInterval=CMTime(value:1,timescale:CMTimeScale(fps))
    cfg.capturesAudio=false;cfg.captureMicrophone=false;cfg.showsCursor=false;cfg.showMouseClicks=false
    cfg.ignoreShadowsSingleWindow=true;cfg.ignoreGlobalClipSingleWindow=true
    cfg.scalesToFit=false;cfg.preservesAspectRatio=true;cfg.queueDepth=8
    cfg.captureDynamicRange = .SDR
    let outCfg=SCRecordingOutputConfiguration();outCfg.outputURL=o.output;outCfg.outputFileType = .mp4;outCfg.videoCodecType = .h264
    guard outCfg.availableOutputFileTypes.contains(.mp4),outCfg.availableVideoCodecTypes.contains(.h264) else {throw Failure(message:"H264/MP4 unavailable; no format fallback")}
    let delegate=RecordingDelegate(),recording=SCRecordingOutput(configuration:outCfg,delegate:delegate)
    let stream=SCStream(filter:filter,configuration:cfg,delegate:delegate)
    let observer=ScreenSampleObserver()
    let sampleQueue=DispatchQueue(label:"design-distill.window-recorder.screen-observer",qos:.userInitiated,autoreleaseFrequency:.workItem)
    var receipt:[String:Any]=["state":"configured","source":windowJSON(window),"filter_content_rect_points":rectJSON(filter.contentRect),"appkit_initialized":true,"appkit_bootstrap":bootstrap,"configuration_main_thread":captureIsMainThread(),"source_filter":"desktopIndependentWindow","capture_mode":wholePreview ? "explicit-whole-window-calibration-preview" : "requested-window-crop","display_capture_used":false,"crop_input_window_local_points":rectJSON(crop),"source_rect_passed_to_api":rectJSON(cfg.sourceRect),"coordinate_validation":"PROVISIONAL; inspect first-frame preview against player bounds before accepting source coverage","source_rect_sdk_wording":"points in the display's logical coordinate system; SDK does not explicitly disambiguate independent-window origin","output_pixels":[width,height],"point_pixel_scale":scale,"even_dimension_policy":"ceil each pixel dimension to next even integer for H264; preserve aspect ratio, no sourceRect expansion","queue_depth":cfg.queueDepth,"fps_requested":fps,"fps_semantics":"maximum requested sampling cadence, not measured source FPS","source_media_fps":"unknown","dropped_frame_count":"unknown; sample status counts are diagnostic and cannot prove dropped frames","duration_requested_seconds":duration,"audio":false,"microphone":false,"cursor":false,"ignore_shadows_single_window":true,"ignore_global_clip_single_window":true,"scales_to_fit":false,"preserves_aspect_ratio":true,"output_file":o.output.path,"os":ProcessInfo.processInfo.operatingSystemVersionString,"started_utc":ISO8601DateFormatter().string(from:Date())]
    try saveJSON(receipt,o.receipt)
    emit(["event":"configured","receipt":o.receipt.path,"window_id":window.windowID,"crop":rectJSON(crop),"output_pixels":[width,height]])
    var streamStarted=false
    var mainLoopIterations=0
    do {
        try signals.requireNotCancelled("before-add-recording-output")
        try stream.addStreamOutput(observer,type:.screen,sampleHandlerQueue:sampleQueue)
        try stream.addRecordingOutput(recording)
        try signals.requireNotCancelled("before-start-capture")
        try await stream.startCapture();streamStarted=true
        // Cancellation during the uncancellable OS await must immediately enter
        // the same stop/finalization path, without waiting for start or duration.
        if signals.requested == nil {
            try await delegate.wait(forFinish:false,seconds:10,signals:signals)
            let until=Date().addingTimeInterval(duration)
            while Date()<until {mainLoopIterations+=1;if signals.requested != nil {break};if let e=delegate.snapshot().2 {throw e};try await Task.sleep(nanoseconds:50_000_000)}
        }
        try await stream.stopCapture();streamStarted=false
        try await delegate.wait(forFinish:true,seconds:10)
        try stream.removeStreamOutput(observer,type:.screen)
        sampleQueue.sync {} // Drain pending callback work before final statistics.
        receipt["screen_sample_statistics"]=observer.snapshot();receipt["main_duration_loop_iterations"]=mainLoopIterations
        let attr=try FileManager.default.attributesOfItem(atPath:o.output.path),bytes=(attr[.size] as? NSNumber)?.int64Value ?? 0
        guard bytes>0 else {throw Failure(message:"Recording ended without a nonempty output file")}
        let asset=AVURLAsset(url:o.output),video=try await asset.loadTracks(withMediaType:.video),audio=try await asset.loadTracks(withMediaType:.audio)
        guard let track=video.first,audio.isEmpty else {throw Failure(message:"Expected at least one video track and zero audio tracks")}
        let size=try await track.load(.naturalSize),actualDuration=try await asset.load(.duration)
        let trackRange=try await track.load(.timeRange)
        let storedSamples=try scanWrittenVideoSamples(asset:asset,track:track)
        receipt["video_track_time_range_seconds"]=["start":CMTimeGetSeconds(trackRange.start),"duration":CMTimeGetSeconds(trackRange.duration)]
        receipt["written_video_samples"]=storedSamples
        receipt["dynamic_coverage_verdict"]="UNASSESSED: compare written sample count/PTS against stream counts and actual source motion; asset duration is not frame coverage"
        receipt["four_or_fewer_written_samples"]=(storedSamples["video_sample_count"] as? Int ?? 0)<=4
        let generator=AVAssetImageGenerator(asset:asset);generator.appliesPreferredTrackTransform=true
        let frame=try await generator.image(at:.zero)
        guard let dest=CGImageDestinationCreateWithURL(o.preview as CFURL,UTType.png.identifier as CFString,1,nil) else {throw Failure(message:"Cannot create preview destination")}
        CGImageDestinationAddImage(dest,frame.image,nil)
        guard CGImageDestinationFinalize(dest) else {throw Failure(message:"Cannot finalize decoded first-frame PNG")}
        receipt["state"]=signals.requested == nil ? "recorded_and_first_frame_decoded_not_visually_verified":"interrupted_recording_finalized_first_frame_decoded_not_visually_verified";receipt["termination_signal"]=signals.requested.map{Int($0)} ?? NSNull();receipt["file_bytes"]=bytes;receipt["output_sha256"]=try sha256File(o.output);receipt["preview_sha256"]=try sha256File(o.preview);receipt["video_tracks"]=video.count;receipt["audio_tracks"]=audio.count;receipt["decoded_video_size"]=[size.width,size.height];receipt["asset_duration_seconds"]=CMTimeGetSeconds(actualDuration);receipt["recording_output_duration_seconds"]=CMTimeGetSeconds(recording.recordedDuration);receipt["preview_file"]=o.preview.path;receipt["preview_frame_time_seconds"]=CMTimeGetSeconds(frame.actualTime);receipt["preview_pixels"]=[frame.image.width,frame.image.height];receipt["events"]=delegate.snapshot().3;receipt["completed_utc"]=ISO8601DateFormatter().string(from:Date())
        try saveJSON(receipt,o.receipt);emit(receipt)
    } catch {
        if streamStarted {try? await stream.stopCapture()}
        receipt["state"]="failed";receipt["error"]=errorJSON(error);receipt["screen_sample_statistics"]=observer.snapshot();receipt["main_duration_loop_iterations"]=mainLoopIterations;receipt["events"]=delegate.snapshot().3;try? saveJSON(receipt,o.receipt);throw error
    }
}
@main struct Main {
    @MainActor static func main() {
        let options:Options
        do {options=try Options(Array(CommandLine.arguments.dropFirst()))}
        catch {emit(["state":"failed","error":errorJSON(error),"capture_completed":false]);exit(1)}
        if options.command == "list" || options.command == "record" {
            // Synchronous native entry: establish AppKit on the initial main
            // thread, then keep its WindowServer/Mach-port event pump running.
            // The async recording task remains on MainActor and exits only
            // after stop/finalization (or a bounded error).
            let app=NSApplication.shared
            _=app.setActivationPolicy(.prohibited)
            Task { @MainActor in await execute(options) }
            app.run()
            emit(["state":"failed","error":"APPKIT_RUN_RETURNED_WITHOUT_TASK_COMPLETION","capture_completed":false])
            exit(70)
        } else {
            // probe/help need no WindowServer/AppKit initialization.
            Task { @MainActor in await execute(options) }
            dispatchMain()
        }
    }
    @MainActor static func execute(_ o:Options) async {
        do {
            guard #available(macOS 15.0,*) else {throw Failure(message:"macOS 15 or newer required for SCRecordingOutput")}
            // Hard process bound protects unattended CLI calls from OS API stalls.
            let limit=(o.command=="record" ? Double(o.values["--duration"]!)!+35 : 15)
            let watchdog=DispatchSource.makeTimerSource(queue:.global());watchdog.schedule(deadline:.now()+limit);watchdog.setEventHandler{emit(["state":"failed","error":"PROCESS_WATCHDOG_TIMEOUT","seconds":limit,"capture_completion":"unverified; any partial file must not be treated as complete"]);exit(70)};watchdog.resume()
            let signals=SignalLatch()
            do {try await run(o,signals)} catch {
                if o.command=="record",!FileManager.default.fileExists(atPath:o.receipt.path) {
                    try? saveJSON(["state":"failed-before-capture","error":errorJSON(error),"requested_bundle":o.values["--bundle"] ?? "","requested_exact_title":o.values["--title"] ?? "","requested_window_id":o.values["--window-id"] ?? "","output_file":o.output.path,"display_capture_used":false,"permission_prompt_requested":false,"capture_completed":false],o.receipt)
                }
                watchdog.cancel();throw error
            }
            watchdog.cancel()
            if let sig=signals.requested {exit(128+sig)}
            exit(0)
        } catch {emit(["state":"failed","error":errorJSON(error),"capture_completed":false]);exit(1)}
    }
}
