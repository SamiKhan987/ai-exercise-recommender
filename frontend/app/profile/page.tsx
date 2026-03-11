"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

type Goal = "fat_loss" | "muscle_gain" | "general_fitness";
type Experience = "beginner" | "intermediate";
type Equipment = "bodyweight_only" | "dumbbell" | "gym";

function calcBmi(weightKg: number, heightCm: number) {
  const h = heightCm / 100;
  if (!h) return 0;
  return weightKg / (h * h);
}

export default function ProfilePage() {
  const router = useRouter();
  const [step, setStep] = useState<1 | 2 | 3 | 4>(1);

  const [age, setAge] = useState(30);
  const [heightCm, setHeightCm] = useState(170);
  const [weightKg, setWeightKg] = useState(75);

  const [goal, setGoal] = useState<Goal>("general_fitness");
  const [experience, setExperience] = useState<Experience>("beginner");
  const [equipment, setEquipment] = useState<Equipment>("bodyweight_only");

  const [kneePain, setKneePain] = useState(false);
  const [backPain, setBackPain] = useState(false);
  const [shoulderIssue, setShoulderIssue] = useState(false);

  const bmi = useMemo(() => {
    return Number(calcBmi(weightKg, heightCm).toFixed(2));
  }, [weightKg, heightCm]);

  const highBmi = bmi >= 30 ? 1 : 0;

  function next() {
    setStep((s) => (s === 4 ? 4 : ((s + 1) as any)));
  }

  function back() {
    setStep((s) => (s === 1 ? 1 : ((s - 1) as any)));
  }

  function startRecommendations() {
    const profile = {
      age,
      bmi,
      goal,
      experience,
      knee_pain: kneePain ? 1 : 0,
      back_pain: backPain ? 1 : 0,
      shoulder_issue: shoulderIssue ? 1 : 0,
      high_bmi: highBmi,
      equipment_level: equipment,
    };

    const params = new URLSearchParams();
    params.set("profile", encodeURIComponent(JSON.stringify(profile)));

    router.push(`/dashboard?${params.toString()}`);
  }

  return (
    <main className="min-h-screen bg-background text-foreground">

      <header className="border-b border-border bg-[#0b0b0f]">
        <div className="mx-auto flex max-w-4xl items-center justify-between px-6 py-6">
          <div>
            <div className="text-sm text-muted-foreground">
              AI Fitness Recommendation System
            </div>
            <div className="text-3xl font-bold bg-gradient-to-r from-purple-400 to-purple-600 bg-clip-text text-transparent">
              Build your workout plan
            </div>
          </div>
          <Badge variant="secondary">Step {step} / 4</Badge>
        </div>
      </header>

      <section className="mx-auto max-w-4xl px-6 py-10">

        <Alert className="mb-8">
          <AlertTitle>Prototype notice</AlertTitle>
          <AlertDescription>
            This system provides general fitness guidance only and does not give medical advice.
          </AlertDescription>
        </Alert>

        {step === 1 && (
          <Card className="border-purple-900/30 shadow-lg">
            <CardHeader>
              <CardTitle>Step 1 — Body metrics</CardTitle>
            </CardHeader>

            <CardContent className="grid gap-6">

              <div className="grid gap-2">
                <Label>Age</Label>
                <Input
                  type="number"
                  value={age}
                  onChange={(e) => setAge(Number(e.target.value))}
                />
              </div>

              <div className="grid gap-2">
                <Label>Height (cm)</Label>
                <Input
                  type="number"
                  value={heightCm}
                  onChange={(e) => setHeightCm(Number(e.target.value))}
                />
              </div>

              <div className="grid gap-2">
                <Label>Weight (kg)</Label>
                <Input
                  type="number"
                  value={weightKg}
                  onChange={(e) => setWeightKg(Number(e.target.value))}
                />
              </div>

              <div className="rounded-xl border border-purple-900/30 p-4">
                <div className="text-sm text-muted-foreground">
                  Calculated BMI
                </div>
                <div className="mt-1 text-3xl font-semibold">{bmi}</div>
              </div>

            </CardContent>
          </Card>
        )}

        {step === 2 && (
          <Card className="border-purple-900/30 shadow-lg">
            <CardHeader>
              <CardTitle>Step 2 — Goals & Equipment</CardTitle>
            </CardHeader>

            <CardContent className="grid gap-6">

              <div className="grid gap-2">
                <Label>Goal</Label>
                <Select value={goal} onValueChange={(v)=>setGoal(v as Goal)}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="fat_loss">Fat Loss</SelectItem>
                    <SelectItem value="muscle_gain">Muscle Gain</SelectItem>
                    <SelectItem value="general_fitness">General Fitness</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="grid gap-2">
                <Label>Experience</Label>
                <Select value={experience} onValueChange={(v)=>setExperience(v as Experience)}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="beginner">Beginner</SelectItem>
                    <SelectItem value="intermediate">Intermediate</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="grid gap-2">
                <Label>Equipment</Label>
                <Select value={equipment} onValueChange={(v)=>setEquipment(v as Equipment)}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="bodyweight_only">Bodyweight</SelectItem>
                    <SelectItem value="dumbbell">Dumbbells</SelectItem>
                    <SelectItem value="gym">Full Gym</SelectItem>
                  </SelectContent>
                </Select>
              </div>

            </CardContent>
          </Card>
        )}

        {step === 3 && (
          <Card className="border-purple-900/30 shadow-lg">
            <CardHeader>
              <CardTitle>Step 3 — Limitations</CardTitle>
            </CardHeader>

            <CardContent className="grid gap-4">

              <label className="flex gap-3 border rounded-xl p-4">
                <input
                  type="checkbox"
                  checked={kneePain}
                  onChange={(e)=>setKneePain(e.target.checked)}
                />
                Knee pain
              </label>

              <label className="flex gap-3 border rounded-xl p-4">
                <input
                  type="checkbox"
                  checked={backPain}
                  onChange={(e)=>setBackPain(e.target.checked)}
                />
                Lower back pain
              </label>

              <label className="flex gap-3 border rounded-xl p-4">
                <input
                  type="checkbox"
                  checked={shoulderIssue}
                  onChange={(e)=>setShoulderIssue(e.target.checked)}
                />
                Shoulder limitation
              </label>

            </CardContent>
          </Card>
        )}

        {step === 4 && (
          <Card className="border-purple-900/30 shadow-lg">
            <CardHeader>
              <CardTitle>Step 4 — Review</CardTitle>
            </CardHeader>

            <CardContent>
              <Button size="lg" onClick={startRecommendations}>
                Generate AI Workout Plan
              </Button>
            </CardContent>
          </Card>
        )}

        <div className="flex justify-between mt-8">
          <Button variant="outline" onClick={back} disabled={step===1}>
            Back
          </Button>

          <Button onClick={next} disabled={step===4}>
            Next
          </Button>
        </div>

      </section>
    </main>
  );
}