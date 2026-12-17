import React, { useEffect, useState } from 'react';
import axios from 'axios';
import {
  ShieldCheck,
  ShieldAlert,
  Activity,
  FileText,
  Terminal,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Play,
  Download,
  RefreshCw,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';

const api = axios.create({ baseURL: '/api' });

type Tab = 'dashboard' | 'vulnerabilities' | 'repairs' | 'verification' | 'reports';

const SEVERITY_COLORS: Record<string, string> = {
  Critical: '#ef4444',
  High: '#f97316',
  Medium: '#eab308',
  Low: '#3b82f6',
  Informational: '#64748b',
};

function DiffViewer({ diff }: { diff: string }) {
  if (!diff) return <p className="text-xs text-slate-500 italic">No diff recorded.</p>;
  return (
    <pre className="bg-[#070a12] border border-slate-800 rounded-lg p-3 text-xs font-mono overflow-x-auto leading-relaxed">
      {diff.split('\n').map((line, i) => {
        let cls = 'text-slate-400';
        if (line.startsWith('+') && !line.startsWith('+++')) cls = 'text-emerald-400 bg-emerald-950/30 block';
        else if (line.startsWith('-') && !line.startsWith('---')) cls = 'text-rose-400 bg-rose-950/30 block';
        else if (line.startsWith('@@')) cls = 'text-indigo-400 block';
        return (
          <span key={i} className={cls}>
            {line}
            {'\n'}
          </span>
        );
      })}
    </pre>
  );
}

export default function App() {
  const [tab, setTab] = useState<Tab>('dashboard');
  const [summary, setSummary] = useState<any>(null);
  const [reports, setReports] = useState<any[]>([]);
  const [projectPath, setProjectPath] = useState('./demo-ecommerce');
  const [scanId, setScanId] = useState<string | null>(null);
  const [scanProgress, setScanProgress] = useState<string>('');
  const [sevFilter, setSevFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');

  const loadData = async () => {
    try {
      const [sumRes, repRes] = await Promise.all([
        api.get('/dashboard/summary'),
        api.get('/reports'),
      ]);
      setSummary(sumRes.data);
      setReports(repRes.data);
    } catch {
      // backend may still be starting
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    if (!scanId) return;
    const timer = setInterval(async () => {
      try {
        const res = await api.get(`/scans/${scanId}/progress`);
        setScanProgress(res.data.progress_message);
        if (res.data.status !== 'running') {
          clearInterval(timer);
          setScanId(null);
          loadData();
        }
      } catch {
        clearInterval(timer);
      }
    }, 1500);
    return () => clearInterval(timer);
  }, [scanId]);

  const triggerScan = async (autoRepair: boolean) => {
    try {
      const res = await api.post('/scans/start', { project_path: projectPath, auto_repair: autoRepair });
      setScanId(res.data.scan_id);
      setScanProgress('Initializing SecureGate AI...');
    } catch (err: any) {
      setScanProgress(err?.response?.data?.detail || 'Failed to start scan');
    }
  };

  const latest = summary?.latest_scan;
  const sevData = summary?.severity_distribution
    ? Object.entries(summary.severity_distribution).map(([name, count]) => ({ name, count }))
    : [];

  const vulnerabilities = (latest?.initial_findings || []).filter((v: any) => {
    if (sevFilter && v.severity !== sevFilter) return false;
    if (statusFilter && v.status !== statusFilter) return false;
    return true;
  });

  return (
    <div className="min-h-screen flex bg-[#090d16] text-slate-100">
      {/* Sidebar */}
      <aside className="w-64 bg-[#0e1422] border-r border-slate-800/80 flex flex-col">
        <div className="p-5 border-b border-slate-800/80 flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-indigo-600/20 border border-indigo-500/40 flex items-center justify-center text-indigo-400">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <div>
            <h1 className="font-bold text-base tracking-tight">SecureGate AI</h1>
            <p className="text-[11px] text-slate-400">Autonomous DevSecOps</p>
          </div>
        </div>

        <nav className="p-3 space-y-1 flex-1 text-sm">
          {[
            { id: 'dashboard', label: 'Overview', icon: Activity },
            { id: 'vulnerabilities', label: 'Vulnerabilities', icon: ShieldAlert },
            { id: 'repairs', label: 'AI Repair Activity', icon: Terminal },
            { id: 'verification', label: 'Verification', icon: CheckCircle2 },
            { id: 'reports', label: 'Reports', icon: FileText },
          ].map((item) => {
            const Icon = item.icon;
            const active = tab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setTab(item.id as Tab)}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg transition ${
                  active
                    ? 'bg-indigo-600/20 text-indigo-300 border border-indigo-500/30'
                    : 'text-slate-400 hover:bg-slate-800/60 hover:text-slate-200'
                }`}
              >
                <Icon className="w-4 h-4" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="p-4 border-t border-slate-800/80 text-xs text-slate-500">
          Manual Git Push Enforced • Local Engine
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-6 md:p-8 overflow-y-auto space-y-6">
        {/* Top Scan Launcher Bar */}
        <div className="bg-[#111827] border border-slate-800 rounded-xl p-4 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3 flex-1 min-w-[260px]">
            <input
              value={projectPath}
              onChange={(e) => setProjectPath(e.target.value)}
              placeholder="Project directory path (e.g. ./demo-ecommerce)"
              className="flex-1 bg-[#090d16] border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
            />
            <button
              onClick={() => triggerScan(true)}
              disabled={!!scanId}
              className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-sm font-medium px-4 py-2 rounded-lg flex items-center gap-2"
            >
              <Play className="w-4 h-4" /> Scan & Repair
            </button>
            <button
              onClick={() => triggerScan(false)}
              disabled={!!scanId}
              className="bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-200 text-sm font-medium px-4 py-2 rounded-lg"
            >
              Audit Only
            </button>
            <button onClick={loadData} className="p-2 text-slate-400 hover:text-white" title="Refresh">
              <RefreshCw className="w-4 h-4" />
            </button>
          </div>
          {scanProgress && (
            <div className="text-xs text-indigo-300 bg-indigo-950/50 border border-indigo-800/50 px-3 py-1.5 rounded-lg">
              {scanProgress}
            </div>
          )}
        </div>

        {/* DASHBOARD OVERVIEW */}
        {tab === 'dashboard' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
              {[
                { label: 'Projects Scanned', value: summary?.total_projects_scanned ?? 0 },
                { label: 'Detected', value: summary?.total_vulnerabilities_detected ?? 0 },
                { label: 'Repaired', value: summary?.vulnerabilities_repaired ?? 0, accent: 'text-emerald-400' },
                { label: 'Unresolved', value: summary?.vulnerabilities_unresolved ?? 0, accent: 'text-rose-400' },
                { label: 'Verification Rate', value: `${summary?.verification_success_rate ?? 0}%`, accent: 'text-indigo-400' },
              ].map((card) => (
                <div key={card.label} className="bg-[#111827] border border-slate-800 rounded-xl p-4">
                  <p className="text-xs text-slate-400 uppercase tracking-wider">{card.label}</p>
                  <p className={`text-2xl font-bold mt-2 ${card.accent || 'text-white'}`}>{card.value}</p>
                </div>
              ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 bg-[#111827] border border-slate-800 rounded-xl p-5">
                <h2 className="text-sm font-semibold text-slate-200 mb-4">Severity Distribution</h2>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={sevData}>
                      <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
                      <YAxis stroke="#94a3b8" fontSize={12} allowDecimals={false} />
                      <Tooltip
                        contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', color: '#f8fafc' }}
                      />
                      <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                        {sevData.map((entry) => (
                          <Cell key={entry.name} fill={SEVERITY_COLORS[entry.name] || '#6366f1'} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="bg-[#111827] border border-slate-800 rounded-xl p-5 space-y-4">
                <h2 className="text-sm font-semibold text-slate-200">Latest Scan Status</h2>
                {latest ? (
                  <div className="space-y-3 text-sm">
                    <div>
                      <p className="text-xs text-slate-400">Project</p>
                      <p className="font-medium">{latest.project_name}</p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-400">Report ID</p>
                      <p className="font-mono text-xs text-indigo-300">{latest.report_id}</p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-400">Final Decision</p>
                      <p className="font-semibold text-amber-300 mt-1">{latest.final_decision}</p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-400">Modified Files</p>
                      <p className="text-xs text-slate-300">{latest.modified_files?.length || 0} file(s)</p>
                    </div>
                  </div>
                ) : (
                  <p className="text-sm text-slate-500">No scans executed yet. Run a scan above or via CLI.</p>
                )}
              </div>
            </div>
          </div>
        )}

        {/* VULNERABILITIES TABLE */}
        {tab === 'vulnerabilities' && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <h2 className="text-lg font-semibold">Vulnerability Management</h2>
              <div className="flex gap-3">
                <select
                  value={sevFilter}
                  onChange={(e) => setSevFilter(e.target.value)}
                  className="bg-[#111827] border border-slate-700 rounded-lg px-3 py-1.5 text-sm"
                >
                  <option value="">All Severities</option>
                  <option value="Critical">Critical</option>
                  <option value="High">High</option>
                  <option value="Medium">Medium</option>
                  <option value="Low">Low</option>
                </select>
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="bg-[#111827] border border-slate-700 rounded-lg px-3 py-1.5 text-sm"
                >
                  <option value="">All Statuses</option>
                  <option value="Detected">Detected</option>
                  <option value="Repaired">Repaired</option>
                  <option value="Unresolved">Unresolved</option>
                </select>
              </div>
            </div>

            <div className="bg-[#111827] border border-slate-800 rounded-xl overflow-hidden">
              <table className="w-full text-sm text-left">
                <thead className="bg-[#0e1422] border-b border-slate-800 text-slate-400">
                  <tr>
                    <th className="p-3">ID</th>
                    <th className="p-3">Type</th>
                    <th className="p-3">Severity</th>
                    <th className="p-3">File : Line</th>
                    <th className="p-3">Scanner</th>
                    <th className="p-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {vulnerabilities.map((v: any) => (
                    <tr key={v.id} className="hover:bg-slate-800/30">
                      <td className="p-3 font-mono text-indigo-300">{v.id}</td>
                      <td className="p-3 font-medium">{v.type}</td>
                      <td className="p-3">
                        <span
                          className="px-2 py-0.5 rounded text-xs font-semibold"
                          style={{ backgroundColor: `${SEVERITY_COLORS[v.severity]}22`, color: SEVERITY_COLORS[v.severity] }}
                        >
                          {v.severity}
                        </span>
                      </td>
                      <td className="p-3 font-mono text-xs text-slate-300">{v.file}:{v.line}</td>
                      <td className="p-3 text-slate-400">{v.scanner}</td>
                      <td className="p-3">{v.status}</td>
                    </tr>
                  ))}
                  {vulnerabilities.length === 0 && (
                    <tr><td colSpan={6} className="p-6 text-center text-slate-500">No vulnerabilities match the current filter.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* AI REPAIR ACTIVITY & DIFFS */}
        {tab === 'repairs' && (
          <div className="space-y-6">
            <h2 className="text-lg font-semibold">AI Autonomous Repair Activity & Code Diffs</h2>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-[#111827] border border-slate-800 rounded-xl p-5 space-y-3">
                <h3 className="text-sm font-semibold text-slate-300">Chronological Activity Log</h3>
                <div className="space-y-2 max-h-96 overflow-y-auto">
                  {(latest?.activities || []).map((ev: any, idx: number) => (
                    <div key={idx} className="border-l-2 border-indigo-500/60 pl-3 py-1 text-xs">
                      <span className="font-semibold text-indigo-300">[{ev.stage}]</span>{' '}
                      <span className="text-slate-200">{ev.message}</span>
                    </div>
                  ))}
                  {(!latest?.activities || latest.activities.length === 0) && (
                    <p className="text-sm text-slate-500">No repair activity recorded yet.</p>
                  )}
                </div>
              </div>

              <div className="space-y-4">
                {(latest?.repair_results || []).map((rr: any) => (
                  <div key={rr.vulnerability_id} className="bg-[#111827] border border-slate-800 rounded-xl p-4 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-sm text-indigo-300">{rr.vulnerability_id} • {rr.affected_file}</span>
                      <span className={`text-xs px-2 py-0.5 rounded ${rr.success ? 'bg-emerald-950 text-emerald-400' : 'bg-rose-950 text-rose-400'}`}>
                        {rr.success ? 'Patched' : 'Failed'}
                      </span>
                    </div>
                    <p className="text-xs text-slate-400">{rr.reason}</p>
                    <DiffViewer diff={rr.diff} />
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* VERIFICATION */}
        {tab === 'verification' && (
          <div className="space-y-6">
            <h2 className="text-lg font-semibold">Evidence-Based Verification Results</h2>
            {latest?.verification ? (
              <div className="bg-[#111827] border border-slate-800 rounded-xl p-6 space-y-5">
                <div className="flex items-center gap-3">
                  {latest.verification.decision === 'VERIFIED' ? (
                    <CheckCircle2 className="w-7 h-7 text-emerald-400" />
                  ) : latest.verification.decision === 'PARTIALLY VERIFIED' ? (
                    <AlertTriangle className="w-7 h-7 text-amber-400" />
                  ) : (
                    <XCircle className="w-7 h-7 text-rose-400" />
                  )}
                  <div>
                    <h3 className="text-lg font-bold">{latest.verification.decision_label}</h3>
                    <p className="text-sm text-slate-400">{latest.verification.git_message}</p>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                  <div className="bg-[#090d16] border border-slate-800 p-4 rounded-lg">
                    <p className="text-xs text-slate-400">Syntax Validation</p>
                    <p className="font-semibold mt-1">{latest.verification.syntax_valid ? 'Passed' : 'Failed'}</p>
                  </div>
                  <div className="bg-[#090d16] border border-slate-800 p-4 rounded-lg">
                    <p className="text-xs text-slate-400">Security / Unit Tests</p>
                    <p className="font-semibold mt-1">{latest.verification.unit_tests_passed ? 'Passed' : 'Failed'}</p>
                    <p className="text-xs text-slate-500 mt-1">{latest.verification.unit_tests_summary}</p>
                  </div>
                  <div className="bg-[#090d16] border border-slate-800 p-4 rounded-lg">
                    <p className="text-xs text-slate-400">Regression Tests</p>
                    <p className="font-semibold mt-1">{latest.verification.regression_tests_passed ? 'Passed' : 'Failed'}</p>
                    <p className="text-xs text-slate-500 mt-1">{latest.verification.regression_tests_summary}</p>
                  </div>
                </div>

                {latest.verification.incomplete_checks?.length > 0 && (
                  <div className="bg-amber-950/30 border border-amber-800/50 rounded-lg p-4 text-xs text-amber-200 space-y-1">
                    <p className="font-semibold">Incomplete / Optional Checks:</p>
                    {latest.verification.incomplete_checks.map((c: string, i: number) => <p key={i}>• {c}</p>)}
                  </div>
                )}
              </div>
            ) : (
              <p className="text-slate-500">No verification run found yet. Run Scan & Repair first.</p>
            )}
          </div>
        )}

        {/* REPORTS */}
        {tab === 'reports' && (
          <div className="space-y-4">
            <h2 className="text-lg font-semibold">Security Assessment Reports</h2>
            <div className="bg-[#111827] border border-slate-800 rounded-xl divide-y divide-slate-800">
              {reports.map((r) => (
                <div key={r.report_id} className="p-4 flex flex-wrap items-center justify-between gap-4">
                  <div>
                    <p className="font-mono text-sm text-indigo-300">{r.report_id}</p>
                    <p className="text-xs text-slate-400">
                      {r.project_name} • {r.total_vulnerabilities} findings • {r.final_decision}
                    </p>
                  </div>
                  <div className="flex gap-2">
                    <a
                      href={`/api/reports/${r.report_id}/download?format=pdf`}
                      className="bg-indigo-600 hover:bg-indigo-500 text-white text-xs px-3 py-1.5 rounded-lg flex items-center gap-1"
                    >
                      <Download className="w-3.5 h-3.5" /> PDF
                    </a>
                    <a
                      href={`/api/reports/${r.report_id}/download?format=json`}
                      className="bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs px-3 py-1.5 rounded-lg flex items-center gap-1"
                    >
                      <Download className="w-3.5 h-3.5" /> JSON
                    </a>
                  </div>
                </div>
              ))}
              {reports.length === 0 && (
                <p className="p-6 text-center text-slate-500">No reports generated yet.</p>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
