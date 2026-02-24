import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { samplesApi } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { Plus, X } from "lucide-react";

const statusVariant = (status: string) => {
  switch (status) {
    case "registered": return "secondary";
    case "in_storage": return "outline";
    case "in_testing": return "warning";
    case "testing_complete": return "success";
    case "reported": return "default";
    case "quarantined": return "destructive";
    default: return "secondary";
  }
};

interface Sample {
  id: string; sample_id: string; description: string; status: string;
  customer_name: string; received_at: string; storage_location: string | null;
  is_forensic: boolean; case_number: string | null;
}

interface CustodyEvent {
  id: string; event_time: string; action: string; location: string | null;
  from_person_id: string | null; to_person_id: string;
}

export function SamplesPage() {
  const [showForm, setShowForm] = useState(false);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const queryClient = useQueryClient();

  const { data: samples, isLoading } = useQuery({
    queryKey: ["samples"],
    queryFn: () => samplesApi.list(),
    select: (res) => res.data as Sample[],
  });

  const { data: custodyEvents } = useQuery({
    queryKey: ["custody", selectedId],
    queryFn: () => samplesApi.getChainOfCustody(selectedId!),
    enabled: !!selectedId,
    select: (res) => res.data as CustodyEvent[],
  });

  const createMutation = useMutation({
    mutationFn: (data: Record<string, unknown>) => samplesApi.create(data),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ["samples"] }); setShowForm(false); },
  });

  const handleCreate = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    createMutation.mutate({
      sample_id: form.get("sample_id"),
      description: form.get("description"),
      customer_name: form.get("customer_name"),
      storage_location: form.get("storage_location") || null,
      is_forensic: form.get("is_forensic") === "on",
      case_number: form.get("case_number") || null,
    });
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-3xl font-bold">Samples</h1>
        <Button onClick={() => setShowForm(!showForm)}>
          {showForm ? <><X className="h-4 w-4 mr-2" /> Cancel</> : <><Plus className="h-4 w-4 mr-2" /> New Sample</>}
        </Button>
      </div>

      {showForm && (
        <Card className="mb-6">
          <CardHeader><CardTitle>Register New Sample</CardTitle></CardHeader>
          <CardContent>
            <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-1">
                <label className="text-sm font-medium">Sample ID *</label>
                <Input name="sample_id" required placeholder="SMP-001" />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Customer Name *</label>
                <Input name="customer_name" required />
              </div>
              <div className="space-y-1 md:col-span-2">
                <label className="text-sm font-medium">Description *</label>
                <Input name="description" required />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Storage Location</label>
                <Input name="storage_location" />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Case Number</label>
                <Input name="case_number" />
              </div>
              <div className="flex items-center gap-2">
                <input type="checkbox" name="is_forensic" id="is_forensic" className="rounded" />
                <label htmlFor="is_forensic" className="text-sm">Forensic Sample</label>
              </div>
              <div className="md:col-span-2">
                <Button type="submit" disabled={createMutation.isPending}>
                  {createMutation.isPending ? "Registering..." : "Register Sample"}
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
              <TableHead>Sample ID</TableHead>
              <TableHead>Description</TableHead>
              <TableHead>Customer</TableHead>
              <TableHead>Status</TableHead>
              <TableHead>Received</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading ? (
              <TableRow><TableCell colSpan={5} className="text-center">Loading...</TableCell></TableRow>
            ) : samples?.length === 0 ? (
              <TableRow><TableCell colSpan={5} className="text-center text-muted-foreground">No samples registered</TableCell></TableRow>
            ) : (
              samples?.map((s) => (
                <TableRow key={s.id} className="cursor-pointer" onClick={() => setSelectedId(s.id === selectedId ? null : s.id)}>
                  <TableCell className="font-medium">{s.sample_id}</TableCell>
                  <TableCell>{s.description}</TableCell>
                  <TableCell>{s.customer_name}</TableCell>
                  <TableCell><Badge variant={statusVariant(s.status) as "default"}>{s.status}</Badge></TableCell>
                  <TableCell>{new Date(s.received_at).toLocaleDateString()}</TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </Card>

      {selectedId && custodyEvents && (
        <Card className="mt-4">
          <CardHeader><CardTitle className="text-lg">Chain of Custody</CardTitle></CardHeader>
          <CardContent>
            {custodyEvents.length === 0 ? (
              <p className="text-sm text-muted-foreground">No custody events recorded</p>
            ) : (
              <div className="space-y-2">
                {custodyEvents.map((e) => (
                  <div key={e.id} className="flex items-center gap-4 text-sm border-l-2 border-primary pl-4 py-1">
                    <Badge variant="outline">{e.action}</Badge>
                    <span className="text-muted-foreground">{new Date(e.event_time).toLocaleString()}</span>
                    {e.location && <span>@ {e.location}</span>}
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
