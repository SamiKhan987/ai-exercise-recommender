"use client";

import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

type Rec = {
  phase: string;
  name: string;
  body_part: string;
  equipment: string;
  difficulty_est: string;
  impact_est: string;
  score: number;
  reasons: string[];
};

export default function DashboardPage(){

  const params = useSearchParams();

  const profile = useMemo(()=>{
    const p = params.get("profile");
    if(!p) return null;
    return JSON.parse(decodeURIComponent(p));
  },[params]);

  const [plan,setPlan] = useState<Rec[]>([]);
  const [loading,setLoading] = useState(true);

  async function fetchRecs(){

    const res = await fetch("http://localhost:8000/recommendations",{
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body: JSON.stringify({profile,top_k:10})
    });

    const data = await res.json();
    setPlan(data.plan);
    setLoading(false);
  }

  useEffect(()=>{
    if(profile) fetchRecs();
  },[profile]);

  if(!profile) return <div className="p-10">Missing profile</div>;

  const phases = ["Warm-up","Main","Cool-down"];

  return (
    <main className="min-h-screen bg-background text-foreground">

      <div className="mx-auto max-w-6xl px-6 py-10">

        <h1 className="text-3xl font-bold mb-8 bg-gradient-to-r from-purple-400 to-purple-600 bg-clip-text text-transparent">
          Your AI Workout Plan
        </h1>

        {loading && <div>Generating recommendations...</div>}

        {!loading && (

          <Tabs defaultValue="Warm-up">

            <TabsList className="mb-6">
              {phases.map(p=>(
                <TabsTrigger key={p} value={p}>{p}</TabsTrigger>
              ))}
            </TabsList>

            {phases.map(phase=>(

              <TabsContent key={phase} value={phase}>

                <div className="grid gap-4">

                  {plan
                    .filter(r=>r.phase===phase)
                    .map((r,i)=>(

                      <Card key={i} className="border-purple-900/30 hover:border-purple-500 transition">

                        <CardHeader>
                          <CardTitle>{r.name}</CardTitle>
                        </CardHeader>

                        <CardContent className="space-y-3 text-sm">

                          <div className="flex gap-2 flex-wrap">
                            <Badge>{r.body_part}</Badge>
                            <Badge variant="secondary">{r.equipment}</Badge>
                            <Badge>{r.difficulty_est}</Badge>
                            <Badge>{r.impact_est}</Badge>
                          </div>

                          <div>
                            Score <b>{r.score.toFixed(3)}</b>
                          </div>

                          <div className="text-muted-foreground">
                            {r.reasons.map((x,j)=>(
                              <div key={j}>• {x}</div>
                            ))}
                          </div>

                        </CardContent>

                      </Card>

                  ))}

                </div>

              </TabsContent>

            ))}

          </Tabs>

        )}

      </div>

    </main>
  );
}