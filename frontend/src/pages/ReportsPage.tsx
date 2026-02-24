import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import Markdown from "react-markdown";
import { reportsApi } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

const statusBadge = (status: string) => {
  const map: Record<string, "secondary" | "warning" | "success" | "outline" | "destructive"> = {
    draft: "secondary",
    preliminary: "warning",
    final: "success",
    amended: "outline",
    superseded: "destructive",
  };
  return <Badge variant={map[status] ?? "default"}>{status}</Badge>;
};

export default function ReportsPage() {
  const qc = useQueryClient();
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ report_number: "", title: "", report_type: "test_report", content_markdown: "" });

  const { data: reports, isLoading } = useQuery({ queryKey: ["reports"], queryFn: () => reportsApi.list() });
  const detail = useQuery({ queryKey: ["report", selectedId], queryFn: () => reportsApi.get(selectedId!), enabled: !!selectedId });
  const versions = useQuery({ queryKey: ["report-versions", selectedId], queryFn: () => reportsApi.getVersions(selectedId!), enabled: !!selectedId });

  const invalidate = () => { qc.invalidateQueries({ queryKey: ["reports"] }); qc.invalidateQueries({ queryKey: ["report", selectedId] }); };
  const createMut = useMutation({ mutationFn: (d: typeof form) => reportsApi.create(d), onSuccess: () => { invalidate(); setShowForm(false); setForm({ report_number: "", title: "", report_type: "test_report", content_markdown: "" }); } });
  const generateMut = useMutation({ mutationFn: (id: string) => reportsApi.generate(id), onSuccess: invalidate });
  const approveMut = useMutation({ mutationFn: (id: string) => reportsApi.approve(id), onSuccess: invalidate });
  const releaseMut = useMutation({ mutationFn: (id: string) => reportsApi.release(id), onSuccess: invalidate });

  const report = detail.data?.data;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Reports</h1>
        <Button onClick={() => setShowForm(!showForm)}>{showForm ? "Cancel" : "New Report"}</Button>
      </div>

      {showForm && (
        <Card>
          <CardHeader><CardTitle>New Report</CardTitle></CardHeader>
          <CardContent>
            <form onSubmit={(e) => { e.preventDefault(); createMut.mutate(form); }} className="grid gap-4 sm:grid-cols-2">
              <Input placeholder="Report Number" value={form.report_number} onChange={(e) => setForm({ ...form, report_number: e.target.value })} required />
              <Input placeholder="Title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
              <select className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm" value={form.report_type} onChange={(e) => setForm({ ...form, report_type: e.target.value })}>
                <option value="test_report">Test Report</option>
                <option value="calibration_certificate">Calibration Certificate</option>
                <option value="summary_report">Summary Report</option>
              </select>
              <div className="sm:col-span-2">
                <textarea className="flex min-h-[120px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm" placeholder="Content (Markdown)" value={form.content_markdown} onChange={(e) => setForm({ ...form, content_markdown: e.target.value })} />
              </div>
              <Button type="submit" disabled={createMut.isPending}>{createMut.isPending ? "Creating…" : "Create Report"}</Button>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardContent className="p-0">
          {isLoading ? (
            <p className="p-6 text-muted-foreground">Loading reports…</p>
          ) : !reports?.data?.length ? (
            <p className="p-6 text-muted-foreground">No reports found.</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Report #</TableHead>
                  <TableHead>Title</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Created</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {reports.data.map((r: Record<string, string>) => (
                  <TableRow key={r.id} className="cursor-pointer" onClick={() => setSelectedId(r.id)}>
                    <TableCell className="font-mono">{r.report_number}</TableCell>
                    <TableCell>{r.title}</TableCell>
                    <TableCell>{r.report_type}</TableCell>
                    <TableCell>{statusBadge(r.status)}</TableCell>
                    <TableCell>{new Date(r.created_at).toLocaleDateString()}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {selectedId && report && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-3">
              {report.title} {statusBadge(report.status)}
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex gap-2">
              <Button variant="outline" onClick={() => generateMut.mutate(selectedId)} disabled={generateMut.isPending}>Generate from Template</Button>
              {(report.status === "draft" || report.status === "preliminary") && (
                <Button variant="secondary" onClick={() => approveMut.mutate(selectedId)} disabled={approveMut.isPending}>Approve</Button>
              )}
              {report.status === "final" && (
                <Button onClick={() => releaseMut.mutate(selectedId)} disabled={releaseMut.isPending}>Release</Button>
              )}
              <Button variant="ghost" onClick={() => setSelectedId(null)}>Close</Button>
            </div>

            <div className="rounded-md border p-4 prose prose-sm max-w-none">
              <Markdown>{report.content_markdown ?? "_No content_"}</Markdown>
            </div>

            <div>
              <h4 className="font-semibold mb-2">Version History</h4>
              {versions.isLoading ? (
                <p className="text-muted-foreground text-sm">Loading…</p>
              ) : !versions.data?.data?.length ? (
                <p className="text-muted-foreground text-sm">No versions yet.</p>
              ) : (
                <ul className="space-y-1 text-sm">
                  {versions.data.data.map((v: Record<string, string>, i: number) => (
                    <li key={i} className="flex gap-2">
                      <span className="font-mono">v{v.version_number}</span>
                      <span className="text-muted-foreground">{new Date(v.created_at).toLocaleString()}</span>
                      {v.change_reason && <span>— {v.change_reason}</span>}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
