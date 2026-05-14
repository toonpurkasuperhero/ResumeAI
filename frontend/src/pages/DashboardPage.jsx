import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useDropzone } from 'react-dropzone'
import toast from 'react-hot-toast'
import { Upload, FileText, Clock, CheckCircle, XCircle, TrendingUp, Loader2, AlertTriangle } from 'lucide-react'
import { resumeApi, billingApi } from '../lib/api'

function UsageBar({ usage }) {
  if (!usage) return null
  const pct = usage.usage_percent
  const color = pct >= 90 ? 'bg-red-500' : pct >= 70 ? 'bg-amber-500' : 'bg-brand-500'
  return (
    <div className="card mb-6">
      <div className="flex items-center justify-between mb-3">
        <div>
          <span className="text-white font-medium capitalize">{usage.plan}</span>
          <span className="text-slate-500 text-sm ml-2">plan</span>
        </div>
        <span className="text-slate-400 text-sm">{usage.analyses_used} / {usage.analyses_limit === 999999 ? '∞' : usage.analyses_limit} analyses</span>
      </div>
      <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
        <div className={`h-full rounded-full transition-all duration-500 ${color}`} style={{ width: `${Math.min(pct, 100)}%` }} />
      </div>
      {pct >= 80 && usage.plan === 'free' && (
        <p className="text-amber-400 text-xs mt-2 flex items-center gap-1">
          <AlertTriangle size={12} />
          {usage.analyses_remaining} analyses remaining. <a href="/billing" className="underline">Upgrade for more →</a>
        </p>
      )}
    </div>
  )
}

function AnalysisCard({ analysis }) {
  const navigate = useNavigate()
  const statusIcon = {
    completed: <CheckCircle size={16} className="text-green-400" />,
    failed: <XCircle size={16} className="text-red-400" />,
    processing: <Loader2 size={16} className="text-brand-400 animate-spin" />,
    pending: <Clock size={16} className="text-slate-400 animate-pulse-soft" />,
  }
  return (
    <div
      onClick={() => analysis.status === 'completed' && navigate(`/analysis/${analysis.id}`)}
      className={`card flex items-center gap-4 transition-all duration-200 ${analysis.status === 'completed' ? 'cursor-pointer hover:border-brand-700/60' : ''}`}
    >
      <div className="w-10 h-10 rounded-xl bg-slate-800 flex items-center justify-center flex-shrink-0">
        <FileText size={18} className="text-slate-400" />
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-white font-medium truncate">{analysis.file_name}</p>
        <p className="text-slate-500 text-xs mt-0.5">{analysis.job_title || 'No job title'} • {new Date(analysis.created_at).toLocaleDateString()}</p>
      </div>
      <div className="flex items-center gap-3 flex-shrink-0">
        {analysis.match_score != null && (
          <div className="flex items-center gap-1">
            <TrendingUp size={14} className="text-brand-400" />
            <span className="text-brand-400 font-bold text-sm">{analysis.match_score}%</span>
          </div>
        )}
        <div className="flex items-center gap-1 text-xs text-slate-400 capitalize">
          {statusIcon[analysis.status]}
          {analysis.status}
        </div>
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const queryClient = useQueryClient()
  const navigate = useNavigate()
  const [jobDescription, setJobDescription] = useState('')
  const [jobTitle, setJobTitle] = useState('')
  const [company, setCompany] = useState('')
  const [file, setFile] = useState(null)

  const { data: usage } = useQuery({ queryKey: ['usage'], queryFn: () => billingApi.usage().then(r => r.data) })
  const { data: analyses, isLoading } = useQuery({
    queryKey: ['analyses'],
    queryFn: () => resumeApi.list().then(r => r.data),
    refetchInterval: (data) => {
      const hasPending = data?.items?.some(a => ['pending', 'processing'].includes(a.status))
      return hasPending ? 3000 : false
    },
  })

  const onDrop = useCallback((files) => setFile(files[0]), [])
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop, accept: { 'application/pdf': ['.pdf'], 'text/plain': ['.txt'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'] },
    maxSize: 10 * 1024 * 1024, maxFiles: 1,
  })

  const submitMutation = useMutation({
    mutationFn: async () => {
      const formData = new FormData()
      if (file) formData.append('file', file)
      formData.append('job_description', jobDescription)
      if (jobTitle) formData.append('job_title', jobTitle)
      if (company) formData.append('company_name', company)
      return resumeApi.create(formData)
    },
    onSuccess: ({ data }) => {
      toast.success('Analysis started! Results ready in ~30 seconds.')
      queryClient.invalidateQueries({ queryKey: ['analyses'] })
      queryClient.invalidateQueries({ queryKey: ['usage'] })
      setFile(null); setJobDescription(''); setJobTitle(''); setCompany('')
    },
    onError: (err) => {
      const detail = err.response?.data?.detail;
      const msg = Array.isArray(detail) ? detail.map(d => d.msg).join(', ') : (detail || 'Failed to start analysis');
      toast.error(msg);
    },
  })

  return (
    <div className="max-w-4xl mx-auto py-8 px-4 animate-fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white">Dashboard</h1>
        <p className="text-slate-400 mt-1">Upload your resume and job description to get started.</p>
      </div>

      <UsageBar usage={usage} />

      {/* Upload form */}
      <div className="card mb-8">
        <h2 className="text-lg font-semibold text-white mb-6">New Analysis</h2>

        <div {...getRootProps()} className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-300
          ${isDragActive ? 'border-brand-500 bg-brand-900/20 upload-zone-active' : 'border-slate-700 hover:border-slate-600'}
          ${file ? 'bg-green-900/10 border-green-700/50' : ''}`}>
          <input {...getInputProps()} id="resume-file-input" />
          <Upload size={28} className={`mx-auto mb-3 ${file ? 'text-green-400' : 'text-slate-500'}`} />
          {file ? (
            <div>
              <p className="text-green-400 font-medium">{file.name}</p>
              <p className="text-slate-500 text-sm mt-1">{(file.size / 1024).toFixed(0)} KB</p>
            </div>
          ) : (
            <div>
              <p className="text-slate-300 font-medium">Drop your resume here</p>
              <p className="text-slate-500 text-sm mt-1">PDF, DOCX, or TXT · Max 10MB</p>
            </div>
          )}
        </div>

        <div className="grid md:grid-cols-2 gap-4 mt-5">
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-1.5">Job title</label>
            <input id="job-title" type="text" className="input" placeholder="e.g. Senior Software Engineer"
              value={jobTitle} onChange={(e) => setJobTitle(e.target.value)} />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-1.5">Company</label>
            <input id="company-name" type="text" className="input" placeholder="e.g. Google"
              value={company} onChange={(e) => setCompany(e.target.value)} />
          </div>
        </div>

        <div className="mt-4">
          <label className="block text-sm font-medium text-slate-300 mb-1.5">
            Job description <span className="text-red-400">*</span>
          </label>
          <textarea id="job-description" className="input min-h-[140px] resize-none"
            placeholder="Paste the full job description here..."
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)} />
        </div>

        <button
          id="submit-analysis"
          onClick={() => submitMutation.mutate()}
          disabled={submitMutation.isPending || !jobDescription || !file}
          className="btn-primary mt-5 w-full justify-center py-3"
        >
          {submitMutation.isPending ? <><Loader2 size={18} className="animate-spin" /> Analyzing...</> : 'Analyze my resume →'}
        </button>
      </div>

      {/* History */}
      <div>
        <h2 className="text-lg font-semibold text-white mb-4">Analysis History</h2>
        {isLoading ? (
          <div className="text-center py-12 text-slate-500"><Loader2 size={24} className="animate-spin mx-auto" /></div>
        ) : analyses?.items?.length ? (
          <div className="space-y-3">
            {analyses.items.map((a) => <AnalysisCard key={a.id} analysis={a} />)}
          </div>
        ) : (
          <div className="card text-center py-16 text-slate-500">
            <FileText size={32} className="mx-auto mb-3 opacity-40" />
            <p className="font-medium">No analyses yet</p>
            <p className="text-sm mt-1">Upload your first resume above to get started.</p>
          </div>
        )}
      </div>
    </div>
  )
}
