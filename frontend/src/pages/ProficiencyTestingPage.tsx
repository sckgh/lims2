import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { ptApi } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export default function ProficiencyTestingPage() {
  const qc = useQueryClient();
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [showResultForm, setShowResultForm] = useState(false);
  const [form, setForm] = useState({ provider: "", program_name: "", scope_area: "", registration_date: "" });
  const [resultForm, setResultForm] = useState({ analyte: "", z_score: "", outcome: "satisfactory" });

  const compliance = useQuery({ queryKey: ["pt-compliance"], queryFn: () => ptApi.checkCompliance() });
  const unsatisfactory = useQuery({ queryKey: ["pt-unsatisfactory"], queryFn: () => ptApi.getUnsatisfactory() });
  const rounds = useQuery({ queryKey: ["pt-rounds"], queryFn: () => ptApi.list() });
  const results = useQuery({ queryKey: ["pt-results", selectedId], queryFn: () => ptApi.getResults(selectedId!), enabled: !!selectedId });

  const invalidate = () => { qc.invalidateQueries({ queryKey: ["pt-rounds"] }); qc.invalidateQueries({ queryKey: ["pt-results", selectedId] }); qc.invalidateQueries({ queryKey: ["pt-compliance"] }); qc.invalidateQueries({ queryKey: ["pt-unsatisfactory"] }); };
  const createMut = useMutation({ mutationFn: (d: typeof form) => ptApi.create(d), onSuccess: () => { invalidate(); setShowForm(false); setForm({ provider: "", program_name: "", scope_area: "", registration_date: "" }); } });
  const addResultMut = useMutation({ mutationFn: (d: typeof resultForm) => ptApi.addResult(selectedId!, { ...d, z_score: parseFloat(d.z_score) }), onSuccess: () => { invalidate(); setShowResultForm(false); setResultForm({ analyte: "", z_score: "", outcome: "satisfactory" }); } });

  const hasUnsatisfactory = (unsatisfactory.data?.data?.length ?? 0) > 0;

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Proficiency Testing</h1>

      {hasUnsatisfactory && (
        <div className="rounded-md border border-destructive bg-destructive/10 p-4 text-destructive text-sm font-medium">
          ⚠ {unsatisfactory.data?.data?.length ?? 0} unsatisfactory result(s) require attention.
        </div>
      )}

      {/* Compliance Summary */}
      <div className="grid gap-4 sm:grid-cols-3">
        {compliance.isLoading ? (
          <Card><CardContent className="p-6 text-muted-foreground">Loading compliance…</CardContent></Card>
        ) : compliance.data?.data ? (
          <>
            <Card>
              <CardHeader>
                <CardDescription>Overall Status</CardDescription>
                <CardTitle><Badge variant={compliance.data.data.compliant ? "success" : "destructive"}>{compliance.data.data.compliant ? "Compliant" : "Non-Compliant"}</Badge></CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardDescription>Total Rounds</CardDescription>
                <CardTitle>{compliance.data.data.total_rounds ?? "—"}</CardTitle>
              </CardHeader>
            </Card>
            <Card>
              <CardHeader>
                <CardDescription>Success Rate</CardDescription>
                <CardTitle>{compliance.data.data.success_rate != null ? `${(compliance.data.data.success_rate * 100).toFixed(1)}%` : "—"}</CardTitle>
              </CardHeader>
            </Card>
          </>
        ) : (
          <Card><CardContent className="p-6 text-muted-foreground">No compliance data.</CardContent></Card>
        )}
      </div>

      {/* Register Round */}
      <div className="flex justify-end">
        <Button onClick={() => setShowForm(!showForm)}>{showForm ? "Cancel" : "Register Round"}</Button>
      </div>

      {showForm && (
        <Card>
          <CardHeader><CardTitle>Register PT Round</CardTitle></CardHeader>
          <CardContent>
            <form onSubmit={(e) => { e.preventDefault(); createMut.mutate(form); }} className="grid gap-4 sm:grid-cols-2">
              <Input placeholder="Provider" value={form.provider} onChange={(e) => setForm({ ...form, provider: e.target.value })} required />
              <Input placeholder="Program Name" value={form.program_name} onChange={(e) => setForm({ ...form, program_name: e.target.value })} required />
              <Input placeholder="Scope Area" value={form.scope_area} onChange={(e) => setForm({ ...form, scope_area: e.target.value })} required />
              <Input type="date" value={form.registration_date} onChange={(e) => setForm({ ...form, registration_date: e.target.value })} required />
              <Button type="submit" disabled={createMut.isPending}>{createMut.isPending ? "Registering…" : "Register"}</Button>
            </form>
          </CardContent>
        </Card>
      )}

      {/* Rounds Table */}
      <Card>
        <CardContent className="p-0">
          {rounds.isLoading ? (
            <p className="p-6 text-muted-foreground">Loading rounds…</p>
          ) : !rounds.data?.data?.length ? (
            <p className="p-6 text-muted-foreground">No PT rounds found.</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Round ID</TableHead>
                  <TableHead>Provider</TableHead>
                  <TableHead>Program</TableHead>
                  <TableHead>Scope</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Registered</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {rounds.data.data.map((r: Record<string, string>) => (
                  <TableRow key={r.id} className="cursor-pointer" onClick={() => setSelectedId(r.id)}>
                    <TableCell className="font-mono">{r.round_id ?? r.id}</TableCell>
                    <TableCell>{r.provider}</TableCell>
                    <TableCell>{r.program_name}</TableCell>
                    <TableCell>{r.scope_area}</TableCell>
                    <TableCell><Badge>{r.status}</Badge></TableCell>
                    <TableCell>{r.registration_date ? new Date(r.registration_date).toLocaleDateString() : "—"}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* Results Panel */}
      {selectedId && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              Results
              <div className="flex gap-2">
                <Button size="sm" variant="outline" onClick={() => setShowResultForm(!showResultForm)}>{showResultForm ? "Cancel" : "Record Result"}</Button>
                <Button size="sm" variant="ghost" onClick={() => setSelectedId(null)}>Close</Button>
              </div>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {showResultForm && (
              <form onSubmit={(e) => { e.preventDefault(); addResultMut.mutate(resultForm); }} className="grid gap-3 sm:grid-cols-3">
                <Input placeholder="Analyte" value={resultForm.analyte} onChange={(e) => setResultForm({ ...resultForm, analyte: e.target.value })} required />
                <Input type="number" step="0.01" placeholder="Z-Score" value={resultForm.z_score} onChange={(e) => setResultForm({ ...resultForm, z_score: e.target.value })} required />
                <select className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm" value={resultForm.outcome} onChange={(e) => setResultForm({ ...resultForm, outcome: e.target.value })}>
                  <option value="satisfactory">Satisfactory</option>
                  <option value="questionable">Questionable</option>
                  <option value="unsatisfactory">Unsatisfactory</option>
                </select>
                <Button type="submit" disabled={addResultMut.isPending}>{addResultMut.isPending ? "Recording…" : "Record"}</Button>
              </form>
            )}

            {results.isLoading ? (
              <p className="text-muted-foreground text-sm">Loading results…</p>
            ) : !results.data?.data?.length ? (
              <p className="text-muted-foreground text-sm">No results recorded.</p>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Analyte</TableHead>
                    <TableHead>Z-Score</TableHead>
                    <TableHead>Outcome</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {results.data.data.map((res: Record<string, string | number>, i: number) => (
                    <TableRow key={i}>
                      <TableCell>{res.analyte}</TableCell>
                      <TableCell className="font-mono">{res.z_score}</TableCell>
                      <TableCell>
                        <Badge variant={res.outcome === "satisfactory" ? "success" : res.outcome === "questionable" ? "warning" : "destructive"}>
                          {res.outcome}
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
