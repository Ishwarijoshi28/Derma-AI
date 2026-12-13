import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../api';
import {
  Camera,
  Upload,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  ChevronRight,
  Trash2,
  RotateCcw,
  X,
} from 'lucide-react';

type AngleKey = 'front' | 'left_profile' | 'right_profile' | 'hairline' | 'top_scalp';

interface AngleConfig {
  key: AngleKey;
  step: string;
  name: string;
  required: boolean;
  guide: string;
}

interface CapturedAngleImage {
  blob: Blob;
  url: string;
  source: 'camera' | 'upload';
  fileName: string;
}

const ANGLES: AngleConfig[] = [
  {
    key: 'front',
    step: '01',
    name: 'Front Face',
    required: true,
    guide: 'Look straight at the camera with a relaxed expression.',
  },
  {
    key: 'left_profile',
    step: '02',
    name: 'Left Profile',
    required: false,
    guide: 'Turn your head gently to the right to expose your left cheek and temple.',
  },
  {
    key: 'right_profile',
    step: '03',
    name: 'Right Profile',
    required: false,
    guide: 'Turn your head gently to the left to expose your right cheek and temple.',
  },
  {
    key: 'hairline',
    step: '04',
    name: 'Hairline & Forehead',
    required: false,
    guide: 'Pull hair back gently to clearly reveal your frontal hairline and forehead.',
  },
  {
    key: 'top_scalp',
    step: '05',
    name: 'Scalp View',
    required: false,
    guide: 'Tilt your head slightly forward to capture crown density and scalp visibility.',
  },
];

const ALLOWED_MIME_TYPES = ['image/jpeg', 'image/png', 'image/webp'];
const MAX_UPLOAD_BYTES = 10 * 1024 * 1024;

export const NewScanView: React.FC = () => {
  const { setActiveScan, setActiveTab } = useAuth();
  const [activeStepIdx, setActiveStepIdx] = useState<number>(0);
  const [capturedImages, setCapturedImages] = useState<Partial<Record<AngleKey, CapturedAngleImage>>>({});
  const [cameraActive, setCameraActive] = useState<boolean>(false);
  const [retakeMode, setRetakeMode] = useState<boolean>(false);
  const [cameraError, setCameraError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const capturedRef = useRef(capturedImages);
  capturedRef.current = capturedImages;

  const activeAngle = ANGLES[activeStepIdx];
  const activeCaptured = capturedImages[activeAngle.key];
  const showLiveStage = !activeCaptured || retakeMode;

  const stopCameraStream = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    setCameraActive(false);
  };

  useEffect(() => {
    return () => {
      stopCameraStream();
      Object.values(capturedRef.current).forEach((item) => {
        if (item) URL.revokeObjectURL(item.url);
      });
    };
  }, []);

  useEffect(() => {
    if (cameraActive && streamRef.current && videoRef.current) {
      videoRef.current.srcObject = streamRef.current;
    }
  }, [cameraActive, activeStepIdx, retakeMode, showLiveStage]);

  const startCamera = async (): Promise<boolean> => {
    setCameraError(null);
    setError(null);
    if (streamRef.current && cameraActive) {
      return true;
    }
    try {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        setCameraError('Camera access is not supported in this browser. Use Upload Image instead.');
        return false;
      }
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 1280 }, height: { ideal: 720 }, facingMode: 'user' },
      });
      streamRef.current = stream;
      setCameraActive(true);
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
      return true;
    } catch {
      setCameraError('Camera unavailable or permission denied. You can upload an image file instead.');
      setCameraActive(false);
      return false;
    }
  };

  const setAngleImage = (angleKey: AngleKey, entry: CapturedAngleImage) => {
    setCapturedImages((prev) => {
      const existing = prev[angleKey];
      if (existing) URL.revokeObjectURL(existing.url);
      return { ...prev, [angleKey]: entry };
    });
  };

  const handlePrimaryCaptureClick = async () => {
    if (!cameraActive || !videoRef.current || !streamRef.current) {
      await startCamera();
      return;
    }
    const video = videoRef.current;
    const canvas = canvasRef.current;
    if (!canvas) return;
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    canvas.toBlob(
      (blob) => {
        if (!blob) return;
        const url = URL.createObjectURL(blob);
        setAngleImage(activeAngle.key, {
          blob,
          url,
          source: 'camera',
          fileName: `${activeAngle.key}.jpg`,
        });
        setRetakeMode(false);
        stopCameraStream();
      },
      'image/jpeg',
      0.9
    );
  };

  const handleUploadAngle = (angleKey: AngleKey, e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;

    if (!ALLOWED_MIME_TYPES.includes(file.type)) {
      setError(`Unsupported file type for ${angleKey}. Please upload a JPEG, PNG, or WEBP image.`);
      return;
    }
    if (file.size > MAX_UPLOAD_BYTES) {
      setError(`Image for ${angleKey} exceeds the 10 MB upload limit.`);
      return;
    }

    setError(null);
    setCameraError(null);
    setRetakeMode(false);
    stopCameraStream();
    const url = URL.createObjectURL(file);
    setAngleImage(angleKey, {
      blob: file,
      url,
      source: 'upload',
      fileName: file.name || `${angleKey}.jpg`,
    });
  };

  const handleRemoveAngle = (angleKey: AngleKey) => {
    setCapturedImages((prev) => {
      const copy = { ...prev };
      if (copy[angleKey]) {
        URL.revokeObjectURL(copy[angleKey]!.url);
        delete copy[angleKey];
      }
      return copy;
    });
    if (activeAngle.key === angleKey) {
      setRetakeMode(false);
    }
  };

  const handleStartRetake = async () => {
    setRetakeMode(true);
    await startCamera();
  };

  const handleSelectStep = (idx: number) => {
    setActiveStepIdx(idx);
    setRetakeMode(false);
    setError(null);
  };

  const handleSubmitAnalysis = async () => {
    if (!capturedImages.front) {
      setError('Please capture or upload the Front Face image to run analysis.');
      setActiveStepIdx(0);
      return;
    }
    setError(null);
    setLoading(true);
    stopCameraStream();

    try {
      const formData = new FormData();
      ANGLES.forEach(({ key }) => {
        const item = capturedImages[key];
        if (item) {
          formData.append(key, item.blob, `${key}.jpg`);
        }
      });

      const scanResult = await api.analyzeScan(formData);
      setActiveScan(scanResult);
      setActiveTab('Analysis');
    } catch (err: any) {
      setError(err.message || 'Scan analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateMockScan = async () => {
    setLoading(true);
    setError(null);
    stopCameraStream();
    try {
      const scanResult = await api.createMockScan();
      setActiveScan(scanResult);
      setActiveTab('Analysis');
    } catch (err: any) {
      setError(err.message || 'Failed to generate demo scan');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-5 animate-in fade-in duration-300">
      {/* Header Row */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-black text-slate-800 dark:text-slate-100 tracking-tight">
            Multi-Angle Guided Scan
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Capture 5 standard clinical angles for facial biomarker and scalp density analysis.
          </p>
        </div>

        <button
          type="button"
          onClick={handleGenerateMockScan}
          disabled={loading}
          className="self-start sm:self-auto px-4 py-2.5 bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white font-bold rounded-xl text-xs flex items-center space-x-2 shadow-md shadow-[#0294a5]/20 hover:opacity-95 disabled:opacity-50 transition-opacity"
        >
          <Sparkles className="w-3.5 h-3.5" />
          <span>Generate Demo Mock Scan</span>
        </button>
      </div>

      {/* Horizontal 5-Step Angle Navigation Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        {ANGLES.map((angle, idx) => {
          const isSelected = idx === activeStepIdx;
          const isCaptured = Boolean(capturedImages[angle.key]);
          return (
            <button
              key={angle.key}
              type="button"
              data-angle-key={angle.key}
              onClick={() => handleSelectStep(idx)}
              className={`text-left px-4 py-3 rounded-2xl transition-all duration-150 relative ${
                isSelected
                  ? 'bg-white dark:bg-slate-900 border-2 border-[#0294a5] shadow-sm'
                  : 'bg-white/75 dark:bg-slate-900/75 border border-slate-200/80 dark:border-slate-800 hover:border-[#0294a5]/50'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-bold text-slate-400 dark:text-slate-500">
                  {angle.step}
                </span>
                {isCaptured && (
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                )}
              </div>
              <div
                className={`text-xs font-extrabold mt-0.5 truncate ${
                  isSelected
                    ? 'text-[#0294a5] dark:text-mint-400'
                    : 'text-slate-700 dark:text-slate-200'
                }`}
              >
                {angle.name}
              </div>
            </button>
          );
        })}
      </div>

      {(error || cameraError) && (
        <div className="bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-300 px-4 py-3 rounded-2xl text-xs flex items-center space-x-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error || cameraError}</span>
        </div>
      )}

      <canvas ref={canvasRef} className="hidden" />

      {/* Main Split Workspace: Guided Capture Stage (Left) + Captured Angles Panel (Right) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Active Step Capture & Upload Card */}
        <section className="lg:col-span-8 bg-white dark:bg-slate-900 rounded-3xl p-6 border border-slate-200/80 dark:border-slate-800 shadow-md transition-colors">
          <div>
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] font-extrabold uppercase tracking-wider text-[#0294a5] dark:text-mint-400">
                STEP {activeStepIdx + 1} OF {ANGLES.length}
              </span>
              {activeCaptured && !retakeMode && (
                <span className="inline-flex items-center space-x-1 text-[11px] font-bold text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/50 px-2.5 py-0.5 rounded-full border border-emerald-200 dark:border-emerald-800">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>{activeCaptured.source === 'camera' ? 'Captured' : 'Uploaded'}</span>
                </span>
              )}
            </div>
            <h3 className="text-lg font-black text-slate-800 dark:text-slate-100 mt-0.5">
              {activeAngle.name}
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              {activeAngle.guide}
            </p>
          </div>

          {/* Camera / Image Viewport */}
          <div className="mt-4 relative aspect-[16/10] sm:aspect-video rounded-2xl bg-[#070b12] overflow-hidden flex items-center justify-center border border-slate-200 dark:border-slate-800">
            {showLiveStage ? (
              <>
                <video
                  ref={videoRef}
                  autoPlay
                  playsInline
                  muted
                  className={`w-full h-full object-cover ${cameraActive ? 'opacity-100' : 'opacity-0'}`}
                />
                <div className="absolute inset-0 pointer-events-none flex items-center justify-center">
                  <div className="w-40 sm:w-44 h-56 sm:h-60 border border-dashed border-white/45 rounded-full" />
                </div>
              </>
            ) : (
              <img
                src={activeCaptured!.url}
                alt={`${activeAngle.name} preview`}
                className="w-full h-full object-cover"
              />
            )}
          </div>

          {/* Per-Step Action Controls */}
          <div className="mt-4 flex flex-wrap items-center gap-3">
            {activeCaptured && !retakeMode ? (
              <>
                <button
                  type="button"
                  onClick={handleStartRetake}
                  className="flex-1 min-w-[160px] py-3 px-4 bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white font-bold rounded-xl text-xs uppercase tracking-wider flex items-center justify-center space-x-2 shadow-md hover:opacity-95 transition-opacity"
                >
                  <RotateCcw className="w-4 h-4" />
                  <span>Retake {activeAngle.name}</span>
                </button>
                <label className="cursor-pointer py-3 px-4 bg-white dark:bg-slate-800 hover:bg-slate-50 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-700 font-semibold rounded-xl text-xs flex items-center justify-center space-x-2 transition-colors">
                  <Upload className="w-4 h-4" />
                  <span>Replace Image</span>
                  <input
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    onChange={(e) => handleUploadAngle(activeAngle.key, e)}
                    className="hidden"
                  />
                </label>
                <button
                  type="button"
                  onClick={() => handleRemoveAngle(activeAngle.key)}
                  className="py-3 px-4 bg-rose-50 dark:bg-rose-950/40 hover:bg-rose-100 dark:hover:bg-rose-900/50 text-rose-600 dark:text-rose-400 border border-rose-200 dark:border-rose-800 font-semibold rounded-xl text-xs flex items-center justify-center space-x-1.5 transition-colors"
                >
                  <Trash2 className="w-4 h-4" />
                  <span>Remove</span>
                </button>
              </>
            ) : (
              <>
                <button
                  type="button"
                  onClick={handlePrimaryCaptureClick}
                  className="flex-1 min-w-[180px] py-3 px-4 bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white font-bold rounded-xl text-xs uppercase tracking-wider flex items-center justify-center space-x-2 shadow-md hover:opacity-95 transition-opacity"
                >
                  <Camera className="w-4 h-4" />
                  <span>
                    {cameraActive ? `Capture ${activeAngle.name}` : `Capture ${activeAngle.name}`}
                  </span>
                </button>
                <label className="cursor-pointer py-3 px-5 bg-white dark:bg-slate-800 hover:bg-slate-50 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-700 font-semibold rounded-xl text-xs flex items-center justify-center space-x-2 transition-colors">
                  <Upload className="w-4 h-4" />
                  <span>Upload Image</span>
                  <input
                    type="file"
                    accept="image/jpeg,image/png,image/webp"
                    onChange={(e) => handleUploadAngle(activeAngle.key, e)}
                    className="hidden"
                  />
                </label>
                {retakeMode && (
                  <button
                    type="button"
                    onClick={() => {
                      setRetakeMode(false);
                      stopCameraStream();
                    }}
                    className="py-3 px-4 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 font-semibold rounded-xl text-xs flex items-center space-x-1"
                  >
                    <X className="w-4 h-4" />
                    <span>Cancel</span>
                  </button>
                )}
              </>
            )}
          </div>
        </section>

        {/* Captured Angles Summary & Submit Panel */}
        <aside className="lg:col-span-4 bg-white dark:bg-slate-900 rounded-3xl p-5 border border-slate-200/80 dark:border-slate-800 shadow-md flex flex-col justify-between transition-colors">
          <div>
            <h3 className="text-base font-extrabold text-slate-800 dark:text-slate-100">
              Captured Angles
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 mb-4">
              Review captured angles before final clinical AI analysis.
            </p>

            <div className="space-y-2.5">
              {ANGLES.map((angle, idx) => {
                const item = capturedImages[angle.key];
                const isSelected = idx === activeStepIdx;
                return (
                  <div
                    key={angle.key}
                    onClick={() => handleSelectStep(idx)}
                    role="button"
                    tabIndex={0}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault();
                        handleSelectStep(idx);
                      }
                    }}
                    className={`p-2.5 rounded-2xl border flex items-center justify-between gap-3 cursor-pointer transition-colors ${
                      isSelected
                        ? 'bg-mint-50/40 dark:bg-slate-800/90 border-[#0294a5]/60'
                        : 'bg-slate-50/70 dark:bg-slate-800/50 border-slate-200/70 dark:border-slate-700/70 hover:bg-slate-100/70 dark:hover:bg-slate-800'
                    }`}
                  >
                    <div className="flex items-center space-x-3 min-w-0">
                      <div className="w-11 h-11 rounded-xl bg-slate-100 dark:bg-slate-700/80 border border-slate-200/70 dark:border-slate-600 flex items-center justify-center overflow-hidden shrink-0">
                        {item ? (
                          <img
                            src={item.url}
                            alt={angle.name}
                            className="w-full h-full object-cover"
                          />
                        ) : (
                          <span className="text-[10px] font-semibold text-slate-400 dark:text-slate-400">
                            None
                          </span>
                        )}
                      </div>
                      <div className="min-w-0">
                        <div className="text-xs font-bold text-slate-800 dark:text-slate-100 truncate">
                          {angle.name}
                        </div>
                        <div
                          className={`text-[11px] truncate ${
                            item
                              ? 'font-semibold text-emerald-600 dark:text-emerald-400'
                              : 'text-slate-400 dark:text-slate-500'
                          }`}
                        >
                          {item
                            ? item.source === 'camera'
                              ? 'Captured ready'
                              : 'Uploaded ready'
                            : 'Pending capture'}
                        </div>
                      </div>
                    </div>

                    {item && (
                      <button
                        type="button"
                        title={`Remove ${angle.name}`}
                        onClick={(e) => {
                          e.stopPropagation();
                          handleRemoveAngle(angle.key);
                        }}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition-colors shrink-0"
                      >
                        <X className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          <button
            type="button"
            onClick={handleSubmitAnalysis}
            disabled={loading || !capturedImages.front}
            className={`mt-5 w-full py-3.5 px-5 bg-gradient-to-r from-[#0294a5] to-[#7d7bf2] text-white font-extrabold rounded-xl text-xs tracking-wider uppercase flex items-center justify-center space-x-2 transition-opacity ${
              loading || !capturedImages.front
                ? 'opacity-40 cursor-not-allowed'
                : 'shadow-lg shadow-[#0294a5]/25 hover:opacity-95'
            }`}
          >
            {loading ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Submitting Scan...</span>
              </>
            ) : (
              <>
                <span>Analyze Scan Now</span>
                <ChevronRight className="w-4 h-4" />
              </>
            )}
          </button>
        </aside>
      </div>
    </div>
  );
};
