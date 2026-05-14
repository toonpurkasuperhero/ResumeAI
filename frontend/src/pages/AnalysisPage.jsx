import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { CheckCircle, XCircle, Lightbulb, TrendingUp, Loader2, ChevronRight } from 'lucide-react'
import { resumeApi } from '../lib/api'

function ScoreCircle({ score }) {
  const color = score >= 70 ? '#22c55e' : score >= 50 ? '#f59e0b' : '#ef4444'
  const circumference = 2 * Math.PI * 45
  const strokeDash = (score / 100) * circumference
  return (
    <div className="relative w-36 h-36 mx-auto">
      <svg viewBox="0 0 100 100" className="w-full h-full -rotate-90">
        <circle cx="50" cy="50" r="45" fill="none" stroke="#1e293b" strokeWidth="8" />
        <circle cx="50" cy="50" r="45" fill="none" stroke={color} strokeWidth="8"
          strokeDasharray={`${strokeDash} ${circumference}`} strokeLinecap="round"
          style={{ transition: 'stroke-dasharray 1s ease' }} />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-3xl font-bold text-white">{score}</span>
        <span className="text-slate-500 text-xs">/ 100</span>
      </div>
    </div>
  )
}

export default function AnalysisPage() {
  const { id } = useParams()
  const { data: analysis, isLoading } = useQuery({
    queryKey: ['analysis', id],
    queryFn: () => resumeApi.get(id).then(r => r.data),
    refetchInterval: (data) => ['pending', 'processing'].includes(data?.status) ? 3000 : false,
  })

  if (isLoading || !analysis) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <Loader2 size={32} className="animate-spin text-brand-400" />
      </div>
    )
  }

  if (['pending', 'processing'].includes(analysis.status)) {
    return (
      <div className="max-w-xl mx-auto py-20 text-center animate-fade-in">
        <div className="w-20 h-20 rounded-full bg-brand-900/50 flex items-center justify-center mx-auto mb-6">
          <Loader2 size={36} className="animate-spin text-brand-400" />
        </div>
        <h1 className="text-2xl font-bold text-white mb-3">Analyzing your resume…</h1>
        <p className="text-slate-400">Our AI is reviewing your resume against the job description. This usually takes 20–40 seconds.</p>
        <div className="mt-6 flex gap-2 justify-center">
          {['Parsing resume', 'Identifying gaps', 'Generating suggestions'].map((step, i) => (
            <div key={step} className="flex items-center gap-1 text-xs text-slate-500">
              <div className="w-1.5 h-1.5 rounded-full bg-brand-500 animate-pulse" style={{ animationDelay: `${i * 0.3}s` }} />
              {step}
            </div>
          ))}
        </div>
      </div>
    )
  }

  if (analysis.status === 'failed') {
    return (
      <div className="max-w-xl mx-auto py-20 text-center animate-fade-in">
        <XCircle size={48} className="text-red-400 mx-auto mb-4" />
        <h1 className="text-2xl font-bold text-white mb-2">Analysis failed</h1>
        <p className="text-slate-400">{analysis.error_message || 'An unexpected error occurred. Please try again.'}</p>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto py-8 px-4 animate-fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white">{analysis.file_name}</h1>
        {analysis.job_title && (
          <p className="text-slate-400 mt-1">{analysis.job_title}{analysis.company_name ? ` at ${analysis.company_name}` : ''}</p>
        )}
      </div>

      {/* Score + summary */}
      <div className="grid md:grid-cols-3 gap-6 mb-8">
        <div className="card text-center">
          <h2 className="text-slate-400 text-sm font-medium mb-4">Match Score</h2>
          <ScoreCircle score={Math.round(analysis.match_score || 0)} />
          <p className="text-slate-500 text-xs mt-3">
            {analysis.match_score >= 70 ? '🟢 Strong match' : analysis.match_score >= 50 ? '🟡 Moderate match' : '🔴 Needs work'}
          </p>
        </div>
        <div className="card md:col-span-2">
          <h2 className="text-slate-400 text-sm font-medium mb-3">AI Summary</h2>
          <p className="text-slate-300 text-sm leading-relaxed">{analysis.summary}</p>

          <div className="grid grid-cols-2 gap-4 mt-5">
            <div className="bg-red-900/20 border border-red-800/40 rounded-xl p-4">
              <p className="text-red-400 text-xs font-medium mb-2 uppercase tracking-wide">Missing Skills</p>
              <div className="flex flex-wrap gap-1.5">
                {(analysis.missing_skills || []).map((s) => (
                  <span key={s} className="text-xs bg-red-900/40 text-red-300 px-2 py-0.5 rounded-full">{s}</span>
                ))}
              </div>
            </div>
            <div className="bg-amber-900/20 border border-amber-800/40 rounded-xl p-4">
              <p className="text-amber-400 text-xs font-medium mb-2 uppercase tracking-wide">Keyword Gaps</p>
              <div className="flex flex-wrap gap-1.5">
                {(analysis.keyword_gaps || []).map((k) => (
                  <span key={k} className="text-xs bg-amber-900/40 text-amber-300 px-2 py-0.5 rounded-full">{k}</span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Suggestions */}
      {analysis.suggestions?.length > 0 && (
        <div className="card mb-6">
          <h2 className="text-white font-semibold mb-4 flex items-center gap-2">
            <Lightbulb size={18} className="text-amber-400" /> Improvement Suggestions
          </h2>
          <div className="space-y-4">
            {analysis.suggestions.map((s, i) => (
              <div key={i} className="flex gap-4 p-4 bg-slate-800/50 rounded-xl">
                <div className="w-8 h-8 rounded-lg bg-amber-900/40 flex items-center justify-center flex-shrink-0">
                  <span className="text-amber-400 text-xs font-bold">{i + 1}</span>
                </div>
                <div>
                  <p className="text-white text-sm font-medium">{s.area}</p>
                  <p className="text-slate-400 text-sm mt-1">{s.issue}</p>
                  <p className="text-brand-400 text-sm mt-1.5 flex items-center gap-1">
                    <ChevronRight size={14} /> {s.recommendation}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Rewritten bullets */}
      {analysis.rewritten_bullets?.length > 0 && (
        <div className="card">
          <h2 className="text-white font-semibold mb-4 flex items-center gap-2">
            <TrendingUp size={18} className="text-green-400" /> AI-Rewritten Bullets
          </h2>
          <div className="space-y-4">
            {analysis.rewritten_bullets.map((b, i) => (
              <div key={i} className="p-4 bg-slate-800/50 rounded-xl">
                <div className="flex items-start gap-3 mb-3">
                  <XCircle size={16} className="text-red-400 mt-0.5 flex-shrink-0" />
                  <p className="text-slate-400 text-sm line-through">{b.original}</p>
                </div>
                <div className="flex items-start gap-3">
                  <CheckCircle size={16} className="text-green-400 mt-0.5 flex-shrink-0" />
                  <p className="text-green-300 text-sm font-medium">{b.rewritten}</p>
                </div>
                <p className="text-slate-500 text-xs mt-2 ml-7">{b.reason}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
