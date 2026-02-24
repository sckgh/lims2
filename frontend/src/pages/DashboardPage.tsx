import { useQuery } from "@tanstack/react-query";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { samplesApi, equipmentApi, ncApi, ptApi } from "@/lib/api";
import { FlaskConical, Wrench, ShieldAlert, Award } from "lucide-react";

export function DashboardPage() {
  const samples = useQuery({ queryKey: ["samples"], queryFn: () => samplesApi.list({ limit: 0 }) });
  const overdue = useQuery({ queryKey: ["equipment-overdue"], queryFn: () => equipmentApi.getOverdue() });
  const openNcs = useQuery({ queryKey: ["nc-open"], queryFn: () => ncApi.list({ status: "open" }) });
  const compliance = useQuery({ queryKey: ["pt-compliance"], queryFn: () => ptApi.checkCompliance() });

  const cards = [
    {
      title: "Samples",
      value: samples.data?.data?.length ?? "—",
      description: "Total registered samples",
      icon: FlaskConical,
      color: "text-blue-600",
    },
    {
      title: "Equipment Overdue",
      value: overdue.data?.data?.length ?? "—",
      description: "Calibrations past due",
      icon: Wrench,
      color: "text-orange-600",
      alert: (overdue.data?.data?.length ?? 0) > 0,
    },
    {
      title: "Open NCs",
      value: openNcs.data?.data?.length ?? "—",
      description: "Active nonconformances",
      icon: ShieldAlert,
      color: "text-red-600",
      alert: (openNcs.data?.data?.length ?? 0) > 0,
    },
    {
      title: "PT Compliance",
      value: compliance.data?.data
        ? `${compliance.data.data.filter((c: { is_compliant: boolean }) => c.is_compliant).length}/${compliance.data.data.length}`
        : "—",
      description: "Scope areas compliant",
      icon: Award,
      color: "text-green-600",
    },
  ];

  return (
    <div>
      <h1 className="text-3xl font-bold mb-6">Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {cards.map((card) => (
          <Card key={card.title}>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                {card.title}
              </CardTitle>
              <card.icon className={`h-5 w-5 ${card.color}`} />
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-2">
                <span className="text-2xl font-bold">{card.value}</span>
                {card.alert && <Badge variant="destructive">Action needed</Badge>}
              </div>
              <p className="text-xs text-muted-foreground mt-1">{card.description}</p>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
