import { Link } from 'react-router-dom'
import { FileText, Zap, Target, TrendingUp, CheckCircle, ArrowRight, Star } from 'lucide-react'

const features = [
  { icon: Target, title: 'Match Score', desc: 'Get a 0–100 compatibility score against the job description instantly.' },
  { icon: Zap, title: 'Keyword Gap Analysis', desc: 'Identify ATS-critical missing keywords that cost you interviews.' },
  { icon: FileText, title: 'AI Rewrite Suggestions', desc: 'GPT-4o powered rewrites that quantify your bullets with real impact.' },
  { icon: TrendingUp, title: 'Career Trend Insights', desc: 'See which skills are trending for your target role in real-time.' },
]

const tiers = [
  { name: 'Free', price: '$0', analyses: '3/month', features: ['Match score', 'Gap analysis', 'Keyword gaps'], cta: 'Get started', highlight: false },
  { name: 'Pro', price: '$19', analyses: '50/month', features: ['Everything in Free', 'AI rewrite suggestions', '1 GB file storage', 'Priority support'], cta: 'Upgrade to Pro', highlight: true },
  { name: 'Enterprise', price: '$79', analyses: 'Unlimited', features: ['Everything in Pro', 'Bulk upload', 'API access', 'Dedicated support', 'Custom AI persona'], cta: 'Contact sales', highlight: false },
]

const stats = [
  { label: 'Resumes Analyzed', value: '50,000+' },
  { label: 'Interview Rate Increase', value: '3.4×' },
  { label: 'Average Match Score Boost', value: '+31pts' },
  { label: 'Uptime SLA', value: '99.5%' },
]

export default function LandingPage() {
  return (
    <div className="min-h-screen">
      {/* Nav */}
      <nav className="fixed top-0 inset-x-0 z-50 border-b border-white/5 bg-slate-950/80 backdrop-blur-xl">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-brand-500 to-violet-600 flex items-center justify-center">
              <FileText size={16} className="text-white" />
            </div>
            <span className="font-bold text-white text-lg">ResumeAI</span>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/login" className="text-slate-400 hover:text-white text-sm font-medium transition-colors">Sign in</Link>
            <Link to="/register" className="btn-primary text-sm px-4 py-2">Get started free</Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="pt-32 pb-20 px-6">
        <div className="max-w-4xl mx-auto text-center animate-fade-in">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-brand-900/40 border border-brand-800/60 text-brand-400 text-xs font-medium mb-8">
            <Star size={12} className="fill-current" />
            AI-powered • 50K+ resumes analyzed
          </div>
          <h1 className="text-5xl md:text-7xl font-extrabold text-white mb-6 leading-tight tracking-tight">
            Get hired faster with{' '}
            <span className="bg-gradient-to-r from-brand-400 to-violet-400 bg-clip-text text-transparent">
              AI resume review
            </span>
          </h1>
          <p className="text-xl text-slate-400 mb-10 max-w-2xl mx-auto leading-relaxed">
            Upload your resume + job description. Get instant gap analysis, missing keywords, 
            match score, and AI-rewritten bullet points — in under 30 seconds.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link to="/register" id="hero-cta-register" className="btn-primary text-base px-8 py-3.5">
              Analyze my resume free <ArrowRight size={18} />
            </Link>
            <Link to="/login" className="btn-secondary text-base px-8 py-3.5">
              Sign in
            </Link>
          </div>
          <p className="mt-5 text-slate-500 text-sm">No credit card required · 3 free analyses/month</p>
        </div>
      </section>

      {/* Stats */}
      <section className="py-16 px-6 border-y border-white/5">
        <div className="max-w-4xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-6">
          {stats.map((s) => (
            <div key={s.label} className="text-center animate-slide-up">
              <div className="text-3xl font-bold text-white mb-1">{s.value}</div>
              <div className="text-slate-500 text-sm">{s.label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section className="py-24 px-6">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-white text-center mb-4">Everything you need to land interviews</h2>
          <p className="text-slate-400 text-center mb-16 max-w-2xl mx-auto">Our AI analyzes your resume against thousands of successful candidates in your industry.</p>
          <div className="grid md:grid-cols-2 gap-6">
            {features.map((f) => (
              <div key={f.title} className="card hover:border-brand-800/60 transition-all duration-300 group">
                <div className="w-12 h-12 rounded-2xl bg-brand-900/50 flex items-center justify-center mb-4 group-hover:bg-brand-900 transition-colors">
                  <f.icon size={22} className="text-brand-400" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">{f.title}</h3>
                <p className="text-slate-400 text-sm leading-relaxed">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section className="py-24 px-6" id="pricing">
        <div className="max-w-5xl mx-auto">
          <h2 className="text-3xl font-bold text-white text-center mb-4">Simple, transparent pricing</h2>
          <p className="text-slate-400 text-center mb-16">Start free. Upgrade when you need more.</p>
          <div className="grid md:grid-cols-3 gap-6">
            {tiers.map((tier) => (
              <div key={tier.name}
                className={`card relative flex flex-col ${tier.highlight ? 'border-brand-700 bg-brand-950/30 ring-1 ring-brand-700/50' : ''}`}
              >
                {tier.highlight && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-4 py-1 rounded-full bg-brand-600 text-white text-xs font-semibold">
                    Most popular
                  </div>
                )}
                <div className="mb-6">
                  <div className="text-slate-400 text-sm mb-1">{tier.name}</div>
                  <div className="text-4xl font-bold text-white">{tier.price}<span className="text-slate-500 text-base font-normal">/mo</span></div>
                  <div className="text-slate-500 text-sm mt-1">{tier.analyses} analyses</div>
                </div>
                <ul className="space-y-3 mb-8 flex-1">
                  {tier.features.map((f) => (
                    <li key={f} className="flex items-center gap-2 text-sm text-slate-300">
                      <CheckCircle size={16} className="text-brand-500 flex-shrink-0" />
                      {f}
                    </li>
                  ))}
                </ul>
                <Link
                  to={tier.name === 'Free' ? '/register' : '/billing'}
                  id={`pricing-cta-${tier.name.toLowerCase()}`}
                  className={tier.highlight ? 'btn-primary justify-center' : 'btn-secondary justify-center'}
                >
                  {tier.cta}
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/5 py-12 px-6">
        <div className="max-w-6xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-lg bg-brand-600 flex items-center justify-center">
              <FileText size={12} className="text-white" />
            </div>
            <span className="text-slate-400 text-sm">© 2026 ResumeAI. All rights reserved.</span>
          </div>
          <div className="flex gap-6 text-slate-500 text-sm">
            <a href="#" className="hover:text-white transition-colors">Privacy</a>
            <a href="#" className="hover:text-white transition-colors">Terms</a>
            <a href="#" className="hover:text-white transition-colors">Status</a>
          </div>
        </div>
      </footer>
    </div>
  )
}
