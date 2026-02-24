import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { ncApi } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

const severityBadge = (s: string) => {
  const map: Record<string, "secondary" | "warning" | "destructive"> = { minor: "secondary", major: "warning", critical: "destructive" };
  return <Badge variant={map[s] ?? "default"}>{s}</Badge>;
};

const statusBadge = (s: string) => {
  const map: Record<string, "destructive" | "warning" | "default" | "outline" | "success"> = {
    open: "destructive", investigating: "warning", corrective_action: "default", verification: "outline", closed: "success",
  };
  return <Badge variant={map[s] ?? "default"}>{s}</Badge>;
};

export default function NonconformancePage() {
  const qc = useQueryClient();
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [showActionForm, setShowActionForm] = useState(false);
  const [form, setForm] = useState({ nc_number: "", title: "", severity: "minor", source: "", description: "" });
  const [rootCause, setRootCause] = useState({ root_cause: "", impact_assessment: "" });
  const [actionForm, setActionForm] = useState({ action_type: "corrective", description: "", assigned_to: "", due_date: "" });
  const [verifyNotes, setVerifyNotes] = useState("");

  const ncs = useQuery({ queryKey: ["ncs"], queryFn: () => ncApi.list() });
  const detail = useQuery({ queryKey: ["nc", selectedId], queryFn: () => ncApi.get(selectedId!), enabled: !!selectedId });
  const actions = useQuery({ queryKey: ["nc-actions", selectedId], queryFn: () => ncApi.getActions(selectedId!), enabled: !!selectedId });

  const invalidate = () => { qc.invalidateQueries({ queryKey: ["ncs"] }); qc.invalidateQueries({ queryKey: ["nc", selectedId] }); qc.invalidateQueries({ queryKey: ["nc-actions", selectedId] }); };
  const createMut = useMutation({ mutationFn: (d: typeof form) => ncApi.create(d), onSuccess: () => { qc.invalidateQueries({ queryKey: ["ncs"] }); setShowForm(false); setForm({ nc_number: "", title: "", severity: "minor", source: "", description: "" }); } });
  const rootCauseMut = useMutation({ mutationFn: (d: typeof rootCause) => ncApi.recordRootCause(selectedId!, d), onSuccess: invalidate });
  const addActionMut = useMutation({ mutationFn: (d: typeof actionForm) => ncApi.addAction(selectedId!, d), onSuccess: () => { invalidate(); setShowActionForm(false); setActionForm({ action_type: "corrective", description: "", assigned_to: "", due_date: "" }); } });
  const verifyMut = useMutation({ mutationFn: (actionId: string) => ncApi.verifyAction(actionId, { notes: verifyNotes, effective: true }), onSuccess: () => { invalidate(); setVerifyNotes(""); } });
  const closeMut = useMutation({ mutationFn: () => ncApi.close(selectedId!), onSuccess: invalidate });

  const nc = detail.data?.data;
  const allActionsVerified = (actions.data?.data?.length ?? 0) > 0 && actions.data?.data?.every((a: Record<string, unknown>) => a.verified);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Nonconformances</h1>
        <Button onClick={() => setShowForm(!showForm)}>{showForm ? "Cancel" : "Raise NC"}</Button>
      </div>

      {showForm && (
        <Card>
          <CardHeader><CardTitle>Raise Nonconformance</CardTitle></CardHeader>
          <CardContent>
            <form onSubmit={(e) => { e.preventDefault(); createMut.mutate(form); }} className="grid gap-4 sm:grid-cols-2">
              <Input placeholder="NC Number" value={form.nc_number} onChange={(e) => setForm({ ...form, nc_number: e.target.value })} required />
              <Input placeholder="Title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
              <select className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm" value={form.severity} onChange={(e) => setForm({ ...form, severity: e.target.value })}>
                <option value="minor">Minor</option>
                <option value="major">Major</option>
                <option value="critical">Critical</option>
              </select>
              <Input placeholder="Source" value={form.source} onChange={(e) => setForm({ ...form, source: e.target.value })} required />
              <div className="sm:col-span-2">
                <textarea className="flex min-h-[80px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm" placeholder="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} required />
              </div>
              <Button type="submit" disabled={createMut.isPending}>{createMut.isPending ? "Raising…" : "Raise NC"}</Button>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardContent className="p-0">
          {ncs.isLoading ? (
            <p className="p-6 text-muted-foreground">Loading…</p>
          ) : !ncs.data?.data?.length ? (
            <p className="p-6 text-muted-foreground">No nonconformances found.</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>NC #</TableHead>
                  <TableHead>Title</TableHead>
                  <TableHead>Severity</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Source</TableHead>
                  <TableHead>Raised</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {ncs.data.data.map((n: Record<string, string>) => (
                  <TableRow key={n.id} className="cursor-pointer" onClick={() => setSelectedId(n.id)}>
                    <TableCell className="font-mono">{n.nc_number}</TableCell>
                    <TableCell>{n.title}</TableCell>
                    <TableCell>{severityBadge(n.severity)}</TableCell>
                    <TableCell>{statusBadge(n.status)}</TableCell>
                    <TableCell>{n.source}</TableCell>
                    <TableCell>{new Date(n.raised_date ?? n.created_at).toLocaleDateString()}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {selectedId && nc && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-3">
              {nc.nc_number} — {nc.title} {severityBadge(nc.severity)} {statusBadge(nc.status)}
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Root Cause */}
            <div>
              <h4 className="font-semibold mb-2">Root Cause</h4>
              {nc.root_cause ? (
                <div className="text-sm space-y-1">
                  <p><strong>Root cause:</strong> {nc.root_cause}</p>
                  <p><strong>Impact:</strong> {nc.impact_assessment}</p>
                </div>
              ) : (
                <form onSubmit={(e) => { e.preventDefault(); rootCauseMut.mutate(rootCause); }} className="grid gap-3 sm:grid-cols-2">
                  <textarea className="flex min-h-[60px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm sm:col-span-2" placeholder="Root cause analysis" value={rootCause.root_cause} onChange={(e) => setRootCause({ ...rootCause, root_cause: e.target.value })} required />
                  <textarea className="flex min-h-[60px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm sm:col-span-2" placeholder="Impact assessment" value={rootCause.impact_assessment} onChange={(e) => setRootCause({ ...rootCause, impact_assessment: e.target.value })} required />
                  <Button type="submit" size="sm" disabled={rootCauseMut.isPending}>{rootCauseMut.isPending ? "Saving…" : "Record Root Cause"}</Button>
                </form>
              )}
            </div>

            {/* Corrective Actions */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold">Corrective Actions</h4>
                <Button size="sm" variant="outline" onClick={() => setShowActionForm(!showActionForm)}>{showActionForm ? "Cancel" : "Add Action"}</Button>
              </div>
              {showActionForm && (
                <form onSubmit={(e) => { e.preventDefault(); addActionMut.mutate(actionForm); }} className="grid gap-3 sm:grid-cols-2 mb-3">
                  <select className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm" value={actionForm.action_type} onChange={(e) => setActionForm({ ...actionForm, action_type: e.target.value })}>
                    <option value="corrective">Corrective</option>
                    <option value="preventive">Preventive</option>
                  </select>
                  <Input placeholder="Assigned to" value={actionForm.assigned_to} onChange={(e) => setActionForm({ ...actionForm, assigned_to: e.target.value })} required />
                  <textarea className="flex min-h-[60px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm sm:col-span-2" placeholder="Description" value={actionForm.description} onChange={(e) => setActionForm({ ...actionForm, description: e.target.value })} required />
                  <Input type="date" value={actionForm.due_date} onChange={(e) => setActionForm({ ...actionForm, due_date: e.target.value })} required />
                  <Button type="submit" size="sm" disabled={addActionMut.isPending}>{addActionMut.isPending ? "Adding…" : "Add Action"}</Button>
                </form>
              )}
              {actions.isLoading ? (
                <p className="text-sm text-muted-foreground">Loading actions…</p>
              ) : !actions.data?.data?.length ? (
                <p className="text-sm text-muted-foreground">No actions recorded.</p>
              ) : (
                <div className="space-y-2">
                  {actions.data.data.map((a: Record<string, unknown>, i: number) => (
                    <div key={i} className="rounded-md border p-3 text-sm space-y-2">
                      <div className="flex items-center gap-2">
                        <Badge variant={a.verified ? "success" : "warning"}>{a.verified ? "Verified" : "Pending"}</Badge>
                        <Badge variant="outline">{a.action_type as string}</Badge>
                        <span className="text-muted-foreground">Due: {a.due_date ? new Date(a.due_date as string).toLocaleDateString() : "—"}</span>
                      </div>
                      <p>{a.description as string}</p>
                      {!a.verified && (
                        <div className="flex gap-2 items-center">
                          <Input placeholder="Verification notes" value={verifyNotes} onChange={(e) => setVerifyNotes(e.target.value)} className="max-w-xs" />
                          <Button size="sm" variant="outline" onClick={() => verifyMut.mutate(a.id as string)} disabled={verifyMut.isPending}>Verify Effectiveness</Button>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="flex gap-2">
              <Button onClick={() => closeMut.mutate()} disabled={closeMut.isPending || !allActionsVerified} title={!allActionsVerified ? "All actions must be verified first" : ""}>
                {closeMut.isPending ? "Closing…" : "Close NC"}
              </Button>
              <Button variant="ghost" onClick={() => setSelectedId(null)}>Close Panel</Button>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
