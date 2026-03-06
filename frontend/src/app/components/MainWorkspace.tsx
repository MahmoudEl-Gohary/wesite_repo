import { useState, useRef } from 'react';
import { Upload, X, Send, FileText, MessageCircle, Loader2, CheckCircle, Download, RefreshCw, Image as ImageIcon } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { uploadImage, generateReport, askQuestion, type ImageResponse, type AnalysisResponse } from '../../api/client';

interface UploadedImage {
  id: string;
  url: string;
  name: string;
  serverId: string;
}

export function MainWorkspace() {
  const [uploadedImages, setUploadedImages] = useState<UploadedImage[]>([]);
  const [selectedImage, setSelectedImage] = useState<UploadedImage | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [activeMode, setActiveMode] = useState<'report' | 'qa'>('report');
  const [question, setQuestion] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [messages, setMessages] = useState<Array<{ type: 'user' | 'ai'; text: string }>>([]);
  const [report, setReport] = useState<string | null>(null);
  const [currentQaAnalysisId, setCurrentQaAnalysisId] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const files = Array.from(e.dataTransfer.files);
    handleFiles(files);
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const files = Array.from(e.target.files);
      handleFiles(files);
    }
  };

  const handleFiles = async (files: File[]) => {
    setIsUploading(true);
    for (const file of files) {
      if (file.type.startsWith('image/')) {
        try {
          const res = await uploadImage(file);
          const newImage: UploadedImage = {
            id: res.id,
            url: res.url,
            name: res.original_name,
            serverId: res.id,
          };
          setUploadedImages(prev => [...prev, newImage]);
          setSelectedImage(prev => prev || newImage);
        } catch (err) {
          console.error('Upload failed:', err);
        }
      }
    }
    setIsUploading(false);
  };

  const removeImage = (id: string) => {
    setUploadedImages(prev => {
      const filtered = prev.filter(img => img.id !== id);
      if (selectedImage && selectedImage.id === id) {
        setSelectedImage(filtered.length > 0 ? filtered[0] : null);
      }
      return filtered;
    });
  };

  const handleGenerateReport = async () => {
    if (!selectedImage) return;
    setIsGenerating(true);
    setReport(null);
    try {
      const res = await generateReport(selectedImage.serverId);
      setReport(res.findings || 'No findings generated.');
    } catch (err) {
      console.error('Report generation failed:', err);
      setReport('Failed to generate report. Please try again.');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSendQuestion = async () => {
    if (!question.trim() || !selectedImage) return;

    const q = question;
    setMessages(prev => [...prev, { type: 'user', text: q }]);
    setQuestion('');
    setIsGenerating(true);

    try {
      const res = await askQuestion(selectedImage.serverId, q, currentQaAnalysisId || undefined);
      if (!currentQaAnalysisId) {
        setCurrentQaAnalysisId(res.id);
      }
      const lastAi = res.qa_messages.filter(m => m.role === 'ai').pop();
      setMessages(prev => [...prev, { type: 'ai', text: lastAi?.content || 'No response.' }]);
    } catch (err) {
      console.error('Q&A failed:', err);
      setMessages(prev => [...prev, { type: 'ai', text: 'Failed to get response. Please try again.' }]);
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-screen overflow-hidden bg-slate-50">
      {/* Header */}
      <div className="bg-white border-b border-slate-200 px-8 py-5">
        <div>
          <h2 className="text-xl font-bold text-slate-900">
            Image Analysis Workspace
          </h2>
          <p className="text-sm text-slate-500 mt-0.5">
            Upload and analyze medical imaging with AI-powered insights
          </p>
        </div>
      </div>

      <div className="flex-1 flex overflow-hidden">
        {/* Left Panel - Upload & Image Gallery */}
        <div className="w-full lg:w-[440px] shrink-0 bg-white border-r border-slate-200 flex flex-col">
          {/* Upload Zone */}
          <div className="p-5 border-b border-slate-100">
            <div
              className={`relative rounded-2xl border-2 border-dashed transition-all duration-300 ${
                isDragging
                  ? 'border-blue-500 bg-blue-50 scale-[1.02]'
                  : 'border-slate-200 hover:border-blue-300 hover:bg-slate-50'
              }`}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
            >
              <div className="p-6 text-center">
                <div className="w-12 h-12 rounded-xl flex items-center justify-center mx-auto mb-3 bg-blue-600 shadow-lg shadow-blue-500/30">
                  <Upload size={24} className="text-white" />
                </div>
                <h3 className="text-base font-semibold text-slate-900 mb-1">
                  Upload X-Ray Images
                </h3>
                <p className="text-slate-500 mb-3 text-sm">
                  Drag and drop or click to browse
                </p>
                <Button
                  onClick={() => fileInputRef.current?.click()}
                  className="rounded-lg bg-blue-600 hover:bg-blue-700 text-white px-5 h-9 text-sm shadow-sm"
                >
                  Select Files
                </Button>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  multiple
                  onChange={handleFileSelect}
                  className="hidden"
                />
                <p className="text-xs text-slate-400 mt-2">
                  JPG, PNG, DICOM • Max 50MB per file
                </p>
              </div>
            </div>
          </div>

          {/* Image Gallery */}
          <div className="flex-1 overflow-auto p-5">
            <div className="flex items-center justify-between mb-3">
              <h4 className="text-sm font-semibold text-slate-900">Uploaded Images</h4>
              {uploadedImages.length > 0 && (
                <span className="text-xs text-slate-400 bg-slate-100 px-2 py-0.5 rounded-full">{uploadedImages.length} files</span>
              )}
            </div>
            
            {uploadedImages.length === 0 ? (
              <div className="text-center py-12">
                <div className="w-16 h-16 rounded-2xl bg-slate-100 flex items-center justify-center mx-auto mb-3">
                  <ImageIcon size={28} className="text-slate-300" />
                </div>
                <p className="text-slate-400 text-sm">No images uploaded yet</p>
              </div>
            ) : (
              <div className="space-y-2.5">
                {uploadedImages.map((image) => (
                  <div
                    key={image.id}
                    className={`group relative rounded-xl overflow-hidden border-2 transition-all duration-200 cursor-pointer ${
                      selectedImage?.id === image.id
                        ? 'border-blue-500 shadow-lg shadow-blue-500/20 ring-2 ring-blue-500/20'
                        : 'border-slate-200 hover:border-slate-300 hover:shadow-md'
                    }`}
                    onClick={() => { setSelectedImage(image); setReport(null); setMessages([]); setCurrentQaAnalysisId(null); }}
                  >
                    <div className="aspect-video bg-slate-900">
                      <img
                        src={image.url}
                        alt={image.name}
                        className="w-full h-full object-contain"
                      />
                    </div>
                    <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
                      <button
                        className="p-1.5 rounded-lg bg-red-500 hover:bg-red-600 text-white shadow-lg transition-colors"
                        aria-label="Delete image"
                        onClick={(e) => {
                          e.stopPropagation();
                          removeImage(image.id);
                        }}
                      >
                        <X size={14} />
                      </button>
                    </div>
                    {selectedImage?.id === image.id && (
                      <div className="absolute top-2 left-2">
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 text-[11px] font-semibold bg-blue-600 text-white rounded-full shadow-lg">
                          <CheckCircle size={12} />
                          Selected
                        </span>
                      </div>
                    )}
                    <div className="px-3 py-2 bg-white border-t border-slate-100">
                      <p className="text-xs font-medium text-slate-700 truncate">{image.name}</p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Middle Panel - Selected Image Viewer */}
        <div className="hidden lg:flex flex-1 flex-col bg-slate-100 p-6">
          {selectedImage ? (
            <div className="flex-1 bg-slate-900 rounded-2xl shadow-2xl overflow-hidden relative">
              <img
                src={selectedImage.url}
                alt="Selected X-ray"
                className="w-full h-full object-contain"
              />
              <div className="absolute bottom-4 left-4 right-4 bg-white/95 backdrop-blur-md rounded-xl p-3 shadow-lg border border-white/50">
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                  <span className="text-sm font-medium text-slate-900">Ready for analysis</span>
                </div>
              </div>
            </div>
          ) : (
            <div className="flex-1 flex items-center justify-center rounded-2xl border-2 border-dashed border-slate-200 bg-white">
              <div className="text-center">
                <div className="w-16 h-16 rounded-2xl flex items-center justify-center mx-auto mb-4 bg-slate-100">
                  <ImageIcon size={32} className="text-slate-300" />
                </div>
                <p className="text-base font-medium text-slate-400 mb-1">No Image Selected</p>
                <p className="text-sm text-slate-400">Upload images to begin analysis</p>
              </div>
            </div>
          )}
        </div>

        {/* Right Panel - Analysis */}
        <div className="w-full lg:w-[480px] shrink-0 bg-white border-l border-slate-200 flex flex-col">
          {/* Mode Toggle */}
          <div className="p-5 border-b border-slate-100">
            <div className="rounded-xl p-1 flex gap-1 bg-slate-100">
              <button
                onClick={() => setActiveMode('report')}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                  activeMode === 'report'
                    ? 'bg-white text-slate-900 shadow-md ring-1 ring-slate-200'
                    : 'text-slate-500 hover:text-slate-700'
                }`}
              >
                <FileText size={16} />
                Report
              </button>
              <button
                onClick={() => setActiveMode('qa')}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                  activeMode === 'qa'
                    ? 'bg-white text-slate-900 shadow-md ring-1 ring-slate-200'
                    : 'text-slate-500 hover:text-slate-700'
                }`}
              >
                <MessageCircle size={16} />
                Visual Q&A
              </button>
            </div>
          </div>

          {/* Content */}
          <div className="flex-1 overflow-auto">
            {activeMode === 'report' ? (
              <div className="p-5">
                {selectedImage ? (
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <h3 className="text-base font-semibold text-slate-900">
                        Diagnostic Report
                      </h3>
                      {report && <Badge variant="ai">AI Generated</Badge>}
                    </div>

                    {!report && !isGenerating && (
                      <div className="text-center py-8">
                        <Button
                          onClick={handleGenerateReport}
                          className="rounded-xl h-11 bg-blue-600 hover:bg-blue-700 text-white shadow-sm gap-2 px-6"
                        >
                          <FileText size={16} />
                          Generate Report
                        </Button>
                      </div>
                    )}

                    {isGenerating && activeMode === 'report' && (
                      <div className="flex items-center justify-center py-12">
                        <div className="flex items-center gap-3">
                          <Loader2 size={20} className="animate-spin text-blue-500" />
                          <span className="text-sm text-slate-600">Generating report...</span>
                        </div>
                      </div>
                    )}

                    {report && (
                      <>
                        <div className="rounded-xl p-5 bg-slate-50 border border-slate-200">
                          <pre className="text-sm text-slate-700 whitespace-pre-wrap font-mono leading-relaxed">
                            {report}
                          </pre>
                        </div>

                        <div className="flex gap-2.5 pt-2">
                          <Button className="flex-1 rounded-xl h-11 bg-blue-600 hover:bg-blue-700 text-white shadow-sm gap-2">
                            <Download size={16} />
                            Download PDF
                          </Button>
                          <Button
                            variant="outline"
                            size="icon"
                            className="rounded-xl size-11 border-slate-200 hover:bg-slate-50"
                            aria-label="Regenerate report"
                            onClick={handleGenerateReport}
                          >
                            <RefreshCw size={16} />
                          </Button>
                        </div>
                      </>
                    )}
                  </div>
                ) : (
                  <div className="h-full flex items-center justify-center text-center px-6 py-16">
                    <div>
                      <div className="w-16 h-16 rounded-2xl bg-slate-100 flex items-center justify-center mx-auto mb-4">
                        <FileText size={28} className="text-slate-300" />
                      </div>
                      <p className="text-base font-medium text-slate-400 mb-1">
                        No Image Selected
                      </p>
                      <p className="text-sm text-slate-400">
                        Select an image to generate a diagnostic report
                      </p>
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div className="flex flex-col h-full">
                {/* Messages */}
                <div className="flex-1 overflow-auto p-5">
                  {messages.length === 0 && !selectedImage ? (
                    <div className="h-full flex items-center justify-center text-center">
                      <div>
                        <div className="w-16 h-16 rounded-2xl bg-slate-100 flex items-center justify-center mx-auto mb-4">
                          <MessageCircle size={28} className="text-slate-300" />
                        </div>
                        <p className="text-base font-medium text-slate-400 mb-1">
                          No Image Selected
                        </p>
                        <p className="text-sm text-slate-400">
                          Select an image to start asking questions
                        </p>
                      </div>
                    </div>
                  ) : messages.length === 0 ? (
                    <div className="h-full flex items-center justify-center text-center">
                      <div>
                        <div className="w-16 h-16 rounded-2xl bg-purple-50 flex items-center justify-center mx-auto mb-4">
                          <MessageCircle size={28} className="text-purple-400" />
                        </div>
                        <p className="text-base font-medium text-slate-700 mb-3">
                          Ask About This Image
                        </p>
                        <div className="space-y-2">
                          <p className="text-sm text-slate-500 rounded-lg px-4 py-2.5 bg-slate-50 border border-slate-100">
                            "What does the cardiac silhouette look like?"
                          </p>
                          <p className="text-sm text-slate-500 rounded-lg px-4 py-2.5 bg-slate-50 border border-slate-100">
                            "Are there any signs of pathology?"
                          </p>
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="space-y-3">
                      {messages.map((msg, idx) => (
                        <div
                          key={idx}
                          className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
                        >
                          <div
                            className={`max-w-[85%] px-4 py-3 text-sm leading-relaxed ${
                              msg.type === 'user'
                                ? 'rounded-2xl rounded-br-md bg-blue-600 text-white'
                                : 'rounded-2xl rounded-bl-md bg-slate-100 text-slate-800 border border-slate-200'
                            }`}
                          >
                            {msg.text}
                          </div>
                        </div>
                      ))}
                      {isGenerating && (
                        <div className="flex justify-start">
                          <div className="px-4 py-3 rounded-2xl rounded-bl-md border border-slate-200 bg-slate-50 flex items-center gap-2">
                            <Loader2 size={14} className="animate-spin text-blue-500" />
                            <span className="text-sm text-slate-600">Analyzing image...</span>
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {/* Input */}
                {selectedImage && (
                  <div className="p-5 border-t border-slate-100 bg-white">
                    <div className="flex gap-2">
                      <Input
                        type="text"
                        value={question}
                        onChange={(e) => setQuestion(e.target.value)}
                        onKeyDown={(e) => e.key === 'Enter' && handleSendQuestion()}
                        placeholder="Ask a question about this X-ray..."
                        className="flex-1 h-11 rounded-xl border-slate-200 bg-slate-50 focus-visible:ring-blue-500/20 focus-visible:border-blue-500 focus-visible:bg-white text-sm"
                        disabled={isGenerating}
                      />
                      <Button
                        size="icon"
                        className="size-11 rounded-xl bg-blue-600 hover:bg-blue-700 text-white shadow-sm disabled:opacity-40"
                        onClick={handleSendQuestion}
                        disabled={!question.trim() || isGenerating}
                        aria-label="Send question"
                      >
                        <Send size={16} />
                      </Button>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
