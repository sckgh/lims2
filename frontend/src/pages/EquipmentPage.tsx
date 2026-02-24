import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { equipmentApi } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { Plus, X, RefreshCw, AlertTriangle } from "lucide-react";

const statusVariant = (status: string) => {
  switch (status) {
    case "active": return "success";
    case "calibration_due": return "warning";
    case "calibration_overdue": return "destructive";
    case "quarantined": return "destructive";
    case "decommissioned": return "secondary";
    default: return "secondary";
  }
};

interface Equipment {
  id: string; equipment_id: string; name: string; equipment_type: string;
  status: string; serial_number: string | null; manufacturer: string | null;
  calibration_interval_days: number | null; next_calibration_due: string | null;
}

interface Calibration {
  id: string; calibrated_at: string; calibrated_by_id: string;
  certificate_number: string | null; notes: string | null;
  next_due: string | null; passed: boolean;
}

interface Check {
  id: string; checked_at: string; checked_by_id: string;
  passed: boolean; notes: string | null;
}

export function EquipmentPage() {
  const [showForm, setShowForm] = useState(false);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const queryClient = useQueryClient();

  const { data: equipment, isLoading } = useQuery({
    queryKey: ["equipment"],
    queryFn: () => equipmentApi.list(),
    select: (res) => res.data as Equipment[],
  });

  const { data: overdue } = useQuery({
    queryKey: ["equipment", "overdue"],
    queryFn: () => equipmentApi.getOverdue(),
    select: (res) => res.data as Equipment[],
  });

  const { data: calibrations } = useQuery({
    queryKey: ["calibrations", selectedId],
    queryFn: () => equipmentApi.getCalibrations(selectedId!),
    enabled: !!selectedId,
    select: (res) => res.data as Calibration[],
  });

  const { data: checks } = useQuery({
    queryKey: ["checks", selectedId],
    queryFn: () => equipmentApi.getChecks(selectedId!),
    enabled: !!selectedId,
    select: (res) => res.data as Check[],
  });

  const createMutation = useMutation({
    mutationFn: (data: Record<string, unknown>) => equipmentApi.create(data),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ["equipment"] }); setShowForm(false); },
  });

  const scanMutation = useMutation({
    mutationFn: () => equipmentApi.scan(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["equipment"] });
      queryClient.invalidateQueries({ queryKey: ["equipment", "overdue"] });
    },
  });

  const handleCreate = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const intervalStr = form.get("calibration_interval_days") as string;
    createMutation.mutate({
      equipment_id: form.get("equipment_id"),
      name: form.get("name"),
      equipment_type: form.get("equipment_type"),
      serial_number: form.get("serial_number") || null,
      manufacturer: form.get("manufacturer") || null,
      calibration_interval_days: intervalStr ? Number(intervalStr) : null,
    });
  };

  return (
    <div>
      {overdue && overdue.length > 0 && (
        <div className="mb-6 flex items-center gap-3 rounded-lg border border-destructive bg-destructive/10 p-4 text-sm">
          <AlertTriangle className="h-5 w-5 text-destructive" />
          <span className="font-medium text-destructive">
            {overdue.length} equipment item{overdue.length > 1 ? "s have" : " has"} overdue calibration
          </span>
        </div>
      )}

      <div className="flex items-center justify-between mb-6">
        <h1 className="text-3xl font-bold">Equipment</h1>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => scanMutation.mutate()} disabled={scanMutation.isPending}>
            <RefreshCw className={`h-4 w-4 mr-2 ${scanMutation.isPending ? "animate-spin" : ""}`} />
            {scanMutation.isPending ? "Scanning..." : "Scan Calibration Status"}
          </Button>
          <Button onClick={() => setShowForm(!showForm)}>
            {showForm ? <><X className="h-4 w-4 mr-2" /> Cancel</> : <><Plus className="h-4 w-4 mr-2" /> New Equipment</>}
          </Button>
        </div>
      </div>

      {showForm && (
        <Card className="mb-6">
          <CardHeader><CardTitle>Add New Equipment</CardTitle></CardHeader>
          <CardContent>
            <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-1">
                <label className="text-sm font-medium">Equipment ID *</label>
                <Input name="equipment_id" required placeholder="EQP-001" />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Name *</label>
                <Input name="name" required />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Type *</label>
                <Input name="equipment_type" required placeholder="e.g., HPLC, Balance" />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Serial Number</label>
                <Input name="serial_number" />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Manufacturer</label>
                <Input name="manufacturer" />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Calibration Interval (days)</label>
                <Input name="calibration_interval_days" type="number" min="1" />
              </div>
              <div className="md:col-span-2">
                <Button type="submit" disabled={createMutation.isPending}>
                  {createMutation.isPending ? "Adding..." : "Add Equipment"}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Equipment ID</TableHead>
              <TableHead>Name</TableHead>
              <TableHead>Type</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Next Calibration</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading ? (
              <TableRow><TableCell colSpan={5} className="text-center">Loading...</TableCell></TableRow>
            ) : equipment?.length === 0 ? (
              <TableRow><TableCell colSpan={5} className="text-center text-muted-foreground">No equipment registered</TableCell></TableRow>
            ) : (
              equipment?.map((eq) => (
                <TableRow key={eq.id} className="cursor-pointer" onClick={() => setSelectedId(eq.id === selectedId ? null : eq.id)}>
                  <TableCell className="font-medium">{eq.equipment_id}</TableCell>
                  <TableCell>{eq.name}</TableCell>
                  <TableCell>{eq.equipment_type}</TableCell>
                  <TableCell><Badge variant={statusVariant(eq.status) as "default"}>{eq.status}</Badge></TableCell>
                  <TableCell>{eq.next_calibration_due ? new Date(eq.next_calibration_due).toLocaleDateString() : "—"}</TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </Card>

      {selectedId && (
        <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
          <Card>
            <CardHeader><CardTitle className="text-lg">Calibration History</CardTitle></CardHeader>
            <CardContent>
              {!calibrations || calibrations.length === 0 ? (
                <p className="text-sm text-muted-foreground">No calibrations recorded</p>
              ) : (
                <div className="space-y-3">
                  {calibrations.map((c) => (
                    <div key={c.id} className="flex items-center gap-3 text-sm border-l-2 border-primary pl-4 py-1">
                      <Badge variant={c.passed ? "success" : "destructive"}>{c.passed ? "Passed" : "Failed"}</Badge>
                      <span className="text-muted-foreground">{new Date(c.calibrated_at).toLocaleDateString()}</span>
                      {c.certificate_number && <span className="text-xs text-muted-foreground">Cert: {c.certificate_number}</span>}
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle className="text-lg">Check History</CardTitle></CardHeader>
            <CardContent>
              {!checks || checks.length === 0 ? (
                <p className="text-sm text-muted-foreground">No checks recorded</p>
              ) : (
                <div className="space-y-3">
                  {checks.map((ch) => (
                    <div key={ch.id} className="flex items-center gap-3 text-sm border-l-2 border-primary pl-4 py-1">
                      <Badge variant={ch.passed ? "success" : "destructive"}>{ch.passed ? "Passed" : "Failed"}</Badge>
                      <span className="text-muted-foreground">{new Date(ch.checked_at).toLocaleDateString()}</span>
                      {ch.notes && <span className="text-xs truncate max-w-48">{ch.notes}</span>}
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
