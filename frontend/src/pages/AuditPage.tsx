import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { auditApi } from "@/lib/api";
import { Card, CardContent } from "@/components/ui/card";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export default function AuditPage() {
  const [filters, setFilters] = useState({ resource_type: "", resource_id: "", event_type: "", start_date: "", end_date: "" });

  const params: Record<string, string> = {};
  if (filters.resource_type) params.resource_type = filters.resource_type;
  if (filters.resource_id) params.resource_id = filters.resource_id;
  if (filters.event_type) params.event_type = filters.event_type;
  if (filters.start_date) params.start_date = filters.start_date;
  if (filters.end_date) params.end_date = filters.end_date;

  const events = useQuery({ queryKey: ["audit", params], queryFn: () => auditApi.query(params) });
  const integrity = useQuery({ queryKey: ["audit-integrity"], queryFn: () => auditApi.verifyIntegrity(), enabled: false });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Audit Trail</h1>
        <div className="flex items-center gap-3">
          <Button variant="outline" onClick={() => integrity.refetch()} disabled={integrity.isFetching}>
            {integrity.isFetching ? "Verifying…" : "Verify Chain Integrity"}
          </Button>
          {integrity.data && (
            <Badge variant={integrity.data.data?.valid ? "success" : "destructive"}>
              {integrity.data.data?.valid ? "Valid" : "Invalid"}
            </Badge>
          )}
        </div>
      </div>

      {/* Filter Bar */}
      <Card>
        <CardContent className="pt-6">
          <div className="grid gap-4 sm:grid-cols-5">
            <select
              className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
              value={filters.resource_type}
              onChange={(e) => setFilters({ ...filters, resource_type: e.target.value })}
            >
              <option value="">All Resource Types</option>
              <option value="sample">Sample</option>
              <option value="equipment">Equipment</option>
              <option value="report">Report</option>
              <option value="test">Test</option>
              <option value="personnel">Personnel</option>
              <option value="nonconformance">Nonconformance</option>
              <option value="proficiency_testing">Proficiency Testing</option>
            </select>
            <Input placeholder="Resource ID" value={filters.resource_id} onChange={(e) => setFilters({ ...filters, resource_id: e.target.value })} />
            <Input placeholder="Event Type" value={filters.event_type} onChange={(e) => setFilters({ ...filters, event_type: e.target.value })} />
            <Input type="date" placeholder="Start Date" value={filters.start_date} onChange={(e) => setFilters({ ...filters, start_date: e.target.value })} />
            <Input type="date" placeholder="End Date" value={filters.end_date} onChange={(e) => setFilters({ ...filters, end_date: e.target.value })} />
          </div>
        </CardContent>
      </Card>

      {/* Events Table */}
      <Card>
        <CardContent className="p-0">
          {events.isLoading ? (
            <p className="p-6 text-muted-foreground">Loading audit events…</p>
          ) : !events.data?.data?.length ? (
            <p className="p-6 text-muted-foreground">No audit events found.</p>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Timestamp</TableHead>
                  <TableHead>Event Type</TableHead>
                  <TableHead>Actor</TableHead>
                  <TableHead>Resource Type</TableHead>
                  <TableHead>Resource ID</TableHead>
                  <TableHead>Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {events.data.data.map((e: Record<string, string>, i: number) => (
                  <TableRow key={i}>
                    <TableCell className="font-mono text-xs">{new Date(e.timestamp).toLocaleString()}</TableCell>
                    <TableCell><Badge variant="outline">{e.event_type}</Badge></TableCell>
                    <TableCell>{e.actor_id}</TableCell>
                    <TableCell>{e.resource_type}</TableCell>
                    <TableCell className="font-mono text-xs">{e.resource_id}</TableCell>
                    <TableCell>{e.action}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
