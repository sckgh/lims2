import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { testsApi } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export default function TestsPage() {
  const qc = useQueryClient();
  const [showMethodForm, setShowMethodForm] = useState(false);
  const [showRequestForm, setShowRequestForm] = useState(false);
  const [selectedRequestId, setSelectedRequestId] = useState<string | null>(null);
  const [methodForm, setMethodForm] = useState({ method_id: "", title: "", version: "", method_type: "chemical", is_accredited: false });
  const [requestForm, setRequestForm] = useState({ sample_id: "", method_id: "", priority: "normal" });

  const methods = useQuery({ queryKey: ["test-methods"], queryFn: () => testsApi.listMethods() });
  const requests = useQuery({ queryKey: ["test-requests"], queryFn: () => testsApi.listRequests() });
  const results = useQuery({ queryKey: ["test-results", selectedRequestId], queryFn: () => testsApi.listResults(selectedRequestId!), enabled: !!selectedRequestId });

  const createMethod = useMutation({ mutationFn: (d: typeof methodForm) => testsApi.createMethod(d), onSuccess: () => { qc.invalidateQueries({ queryKey: ["test-methods"] }); setShowMethodForm(false); setMethodForm({ method_id: "", title: "", version: "", method_type: "chemical", is_accredited: false }); } });
  const createRequest = useMutation({ mutationFn: (d: typeof requestForm) => testsApi.createRequest(d), onSuccess: () => { qc.invalidateQueries({ queryKey: ["test-requests"] }); setShowRequestForm(false); setRequestForm({ sample_id: "", method_id: "", priority: "normal" }); } });

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Tests</h1>

      {/* Methods Section */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-semibold">Methods</h2>
          <Button onClick={() => setShowMethodForm(!showMethodForm)}>{showMethodForm ? "Cancel" : "New Method"}</Button>
        </div>

        {showMethodForm && (
          <Card>
            <CardHeader><CardTitle>New Method</CardTitle></CardHeader>
            <CardContent>
              <form onSubmit={(e) => { e.preventDefault(); createMethod.mutate(methodForm); }} className="grid gap-4 sm:grid-cols-2">
                <Input placeholder="Method ID" value={methodForm.method_id} onChange={(e) => setMethodForm({ ...methodForm, method_id: e.target.value })} required />
                <Input placeholder="Title" value={methodForm.title} onChange={(e) => setMethodForm({ ...methodForm, title: e.target.value })} required />
                <Input placeholder="Version" value={methodForm.version} onChange={(e) => setMethodForm({ ...methodForm, version: e.target.value })} required />
                <select className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm" value={methodForm.method_type} onChange={(e) => setMethodForm({ ...methodForm, method_type: e.target.value })}>
                  <option value="chemical">Chemical</option>
                  <option value="physical">Physical</option>
                  <option value="biological">Biological</option>
                  <option value="instrumental">Instrumental</option>
                </select>
                <label className="flex items-center gap-2 text-sm">
                  <input type="checkbox" checked={methodForm.is_accredited} onChange={(e) => setMethodForm({ ...methodForm, is_accredited: e.target.checked })} />
                  Accredited
                </label>
                <Button type="submit" disabled={createMethod.isPending}>{createMethod.isPending ? "Creating…" : "Create Method"}</Button>
              </form>
            </CardContent>
          </Card>
        )}

        <Card>
          <CardContent className="p-0">
            {methods.isLoading ? (
              <p className="p-6 text-muted-foreground">Loading methods…</p>
            ) : !methods.data?.data?.length ? (
              <p className="p-6 text-muted-foreground">No methods found.</p>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Method ID</TableHead>
                    <TableHead>Title</TableHead>
                    <TableHead>Version</TableHead>
                    <TableHead>Type</TableHead>
                    <TableHead>Accredited</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {methods.data.data.map((m: Record<string, string | boolean>) => (
                    <TableRow key={m.id as string}>
                      <TableCell className="font-mono">{m.method_id as string}</TableCell>
                      <TableCell>{m.title as string}</TableCell>
                      <TableCell>{m.version as string}</TableCell>
                      <TableCell>{m.method_type as string}</TableCell>
                      <TableCell>{m.is_accredited ? <Badge variant="success">Yes</Badge> : <Badge variant="secondary">No</Badge>}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Test Requests Section */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-semibold">Test Requests</h2>
          <Button onClick={() => setShowRequestForm(!showRequestForm)}>{showRequestForm ? "Cancel" : "New Request"}</Button>
        </div>

        {showRequestForm && (
          <Card>
            <CardHeader><CardTitle>New Test Request</CardTitle></CardHeader>
            <CardContent>
              <form onSubmit={(e) => { e.preventDefault(); createRequest.mutate(requestForm); }} className="grid gap-4 sm:grid-cols-2">
                <Input placeholder="Sample ID" value={requestForm.sample_id} onChange={(e) => setRequestForm({ ...requestForm, sample_id: e.target.value })} required />
                <Input placeholder="Method ID" value={requestForm.method_id} onChange={(e) => setRequestForm({ ...requestForm, method_id: e.target.value })} required />
                <select className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm" value={requestForm.priority} onChange={(e) => setRequestForm({ ...requestForm, priority: e.target.value })}>
                  <option value="low">Low</option>
                  <option value="normal">Normal</option>
                  <option value="high">High</option>
                  <option value="urgent">Urgent</option>
                </select>
                <Button type="submit" disabled={createRequest.isPending}>{createRequest.isPending ? "Creating…" : "Create Request"}</Button>
              </form>
            </CardContent>
          </Card>
        )}

        <Card>
          <CardContent className="p-0">
            {requests.isLoading ? (
              <p className="p-6 text-muted-foreground">Loading requests…</p>
            ) : !requests.data?.data?.length ? (
              <p className="p-6 text-muted-foreground">No test requests found.</p>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Request ID</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Priority</TableHead>
                    <TableHead>Created</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {requests.data.data.map((r: Record<string, string>) => (
                    <TableRow key={r.id} className="cursor-pointer" onClick={() => setSelectedRequestId(r.id)}>
                      <TableCell className="font-mono">{r.request_id ?? r.id}</TableCell>
                      <TableCell><Badge>{r.status}</Badge></TableCell>
                      <TableCell>{r.priority}</TableCell>
                      <TableCell>{new Date(r.created_at).toLocaleDateString()}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Results Panel */}
      {selectedRequestId && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              Results for {selectedRequestId}
              <Button variant="ghost" onClick={() => setSelectedRequestId(null)}>Close</Button>
            </CardTitle>
          </CardHeader>
          <CardContent>
            {results.isLoading ? (
              <p className="text-muted-foreground">Loading results…</p>
            ) : !results.data?.data?.length ? (
              <p className="text-muted-foreground">No results recorded yet.</p>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Analyte</TableHead>
                    <TableHead>Value</TableHead>
                    <TableHead>Unit</TableHead>
                    <TableHead>Status</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {results.data.data.map((res: Record<string, string>, i: number) => (
                    <TableRow key={i}>
                      <TableCell>{res.analyte}</TableCell>
                      <TableCell className="font-mono">{res.value}</TableCell>
                      <TableCell>{res.unit}</TableCell>
                      <TableCell><Badge variant={res.status === "pass" ? "success" : "destructive"}>{res.status}</Badge></TableCell>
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
