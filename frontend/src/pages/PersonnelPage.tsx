import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { personnelApi } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export default function PersonnelPage() {
  const qc = useQueryClient();
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [showQualForm, setShowQualForm] = useState(false);
  const [showTrainForm, setShowTrainForm] = useState(false);
  const [form, setForm] = useState({ employee_id: "", full_name: "", position: "", department: "", hire_date: "" });
  const [qualForm, setQualForm] = useState({ qualification_type: "", title: "", issued_date: "", expiry_date: "" });
  const [trainForm, setTrainForm] = useState({ training_type: "", title: "", completed_date: "", trainer: "" });

  const personnel = useQuery({ queryKey: ["personnel"], queryFn: () => personnelApi.list() });
  const detail = useQuery({ queryKey: ["personnel", selectedId], queryFn: () => personnelApi.get(selectedId!), enabled: !!selectedId });

  const invalidate = () => { qc.invalidateQueries({ queryKey: ["personnel"] }); qc.invalidateQueries({ queryKey: ["personnel", selectedId] }); };
  const createMut = useMutation({ mutationFn: (d: typeof form) => personnelApi.create(d), onSuccess: () => { invalidate(); setShowForm(false); setForm({ employee_id: "", full_name: "", position: "", department: "", hire_date: "" }); } });
  const addQual = useMutation({ mutationFn: (d: typeof qualForm) => personnelApi.addQualification(selectedId!, d), onSuccess: () => { invalidate(); setShowQualForm(false); setQualForm({ qualification_type: "", title: "", issued_date: "", expiry_date: "" }); } });
  const addTrain = useMutation({ mutationFn: (d: typeof trainForm) => personnelApi.addTraining(selectedId!, d), onSuccess: () => { invalidate(); setShowTrainForm(false); setTrainForm({ training_type: "", title: "", completed_date: "", trainer: "" }); } });

  const person = detail.data?.data;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Personnel</h1>
        <Button onClick={() => setShowForm(!showForm)}>{showForm ? "Cancel" : "New Personnel"}</Button>
      </div>

      {showForm && (
        <Card>
          <CardHeader><CardTitle>New Personnel</CardTitle></CardHeader>
          <CardContent>
            <form onSubmit={(e) => { e.preventDefault(); createMut.mutate(form); }} className="grid gap-4 sm:grid-cols-2">
              <Input placeholder="Employee ID" value={form.employee_id} onChange={(e) => setForm({ ...form, employee_id: e.target.value })} required />
              <Input placeholder="Full Name" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} required />
              <Input placeholder="Position" value={form.position} onChange={(e) => setForm({ ...form, position: e.target.value })} required />
              <Input placeholder="Department" value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })} required />
              <Input type="date" placeholder="Hire Date" value={form.hire_date} onChange={(e) => setForm({ ...form, hire_date: e.target.value })} required />
              <Button type="submit" disabled={createMut.isPending}>{createMut.isPending ? "Creating…" : "Create"}</Button>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardContent className="p-0">
          {personnel.isLoading ? (
            <p className="p-6 text-muted-foreground">Loading personnel…</p>
          ) : !personnel.data?.data?.length ? (
            <p className="p-6 text-muted-foreground">No personnel found.</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Employee ID</TableHead>
                  <TableHead>Full Name</TableHead>
                  <TableHead>Position</TableHead>
                  <TableHead>Department</TableHead>
                  <TableHead>Hire Date</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {personnel.data.data.map((p: Record<string, string>) => (
                  <TableRow key={p.id} className="cursor-pointer" onClick={() => setSelectedId(p.id)}>
                    <TableCell className="font-mono">{p.employee_id}</TableCell>
                    <TableCell>{p.full_name}</TableCell>
                    <TableCell>{p.position}</TableCell>
                    <TableCell>{p.department}</TableCell>
                    <TableCell>{p.hire_date ? new Date(p.hire_date).toLocaleDateString() : "—"}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {selectedId && person && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              {person.full_name}
              <Button variant="ghost" onClick={() => setSelectedId(null)}>Close</Button>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Qualifications */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold">Qualifications</h4>
                <Button size="sm" variant="outline" onClick={() => setShowQualForm(!showQualForm)}>{showQualForm ? "Cancel" : "Add Qualification"}</Button>
              </div>
              {showQualForm && (
                <form onSubmit={(e) => { e.preventDefault(); addQual.mutate(qualForm); }} className="grid gap-3 sm:grid-cols-2 mb-3">
                  <Input placeholder="Type" value={qualForm.qualification_type} onChange={(e) => setQualForm({ ...qualForm, qualification_type: e.target.value })} required />
                  <Input placeholder="Title" value={qualForm.title} onChange={(e) => setQualForm({ ...qualForm, title: e.target.value })} required />
                  <Input type="date" placeholder="Issued" value={qualForm.issued_date} onChange={(e) => setQualForm({ ...qualForm, issued_date: e.target.value })} required />
                  <Input type="date" placeholder="Expiry" value={qualForm.expiry_date} onChange={(e) => setQualForm({ ...qualForm, expiry_date: e.target.value })} />
                  <Button type="submit" size="sm" disabled={addQual.isPending}>{addQual.isPending ? "Adding…" : "Add"}</Button>
                </form>
              )}
              {person.qualifications?.length ? (
                <ul className="space-y-1 text-sm">
                  {person.qualifications.map((q: Record<string, string>, i: number) => (
                    <li key={i} className="flex items-center gap-2">
                      <Badge variant="outline">{q.qualification_type}</Badge>
                      <span>{q.title}</span>
                      <span className="text-muted-foreground">expires {q.expiry_date ? new Date(q.expiry_date).toLocaleDateString() : "N/A"}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-muted-foreground">No qualifications recorded.</p>
              )}
            </div>

            {/* Training Records */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold">Training Records</h4>
                <Button size="sm" variant="outline" onClick={() => setShowTrainForm(!showTrainForm)}>{showTrainForm ? "Cancel" : "Add Training"}</Button>
              </div>
              {showTrainForm && (
                <form onSubmit={(e) => { e.preventDefault(); addTrain.mutate(trainForm); }} className="grid gap-3 sm:grid-cols-2 mb-3">
                  <Input placeholder="Type" value={trainForm.training_type} onChange={(e) => setTrainForm({ ...trainForm, training_type: e.target.value })} required />
                  <Input placeholder="Title" value={trainForm.title} onChange={(e) => setTrainForm({ ...trainForm, title: e.target.value })} required />
                  <Input type="date" placeholder="Completed" value={trainForm.completed_date} onChange={(e) => setTrainForm({ ...trainForm, completed_date: e.target.value })} required />
                  <Input placeholder="Trainer" value={trainForm.trainer} onChange={(e) => setTrainForm({ ...trainForm, trainer: e.target.value })} />
                  <Button type="submit" size="sm" disabled={addTrain.isPending}>{addTrain.isPending ? "Adding…" : "Add"}</Button>
                </form>
              )}
              {person.training_records?.length ? (
                <ul className="space-y-1 text-sm">
                  {person.training_records.map((t: Record<string, string>, i: number) => (
                    <li key={i} className="flex items-center gap-2">
                      <Badge variant="secondary">{t.training_type}</Badge>
                      <span>{t.title}</span>
                      <span className="text-muted-foreground">{new Date(t.completed_date).toLocaleDateString()}</span>
                      {t.trainer && <span className="text-muted-foreground">by {t.trainer}</span>}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-muted-foreground">No training records.</p>
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
