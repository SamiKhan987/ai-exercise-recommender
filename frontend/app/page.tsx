"use client";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function HomePage() {
  return (
    <main className="min-h-screen bg-background">
      {/* Top bar
      <header className="border-b">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-xl bg-foreground/10" />
            <div className="leading-tight">
              <div className="font-semibold">AI Exercise Recommender</div>
              <div className="text-sm text-muted-foreground">
                Personalized workout suggestions (demo)
              </div>
            </div>
          </div>

          <Badge variant="secondary">Prototype • Non-medical</Badge>
        </div>
      </header> */}

      {/* Hero */}
      <section className="mx-auto max-w-6xl px-6 py-14">
        <div className="grid gap-10 md:grid-cols-2 md:items-center">
          <div>
            <h1 className="text-4xl font-semibold tracking-tight">
              Personalized workouts that respect your limitations.
            </h1>
            <p className="mt-4 text-lg text-muted-foreground">
              This prototype uses a hybrid AI approach (safety rules + ML ranking)
              to recommend exercises based on your profile, equipment, and health constraints.
            </p>

            <div className="mt-6 flex flex-wrap gap-3">
              <a href="/profile">
                <Button size="lg">Start Recommendation</Button>
              </a>

              <Button
                size="lg"
                variant="outline"
                onClick={() => {
                  document
                    .getElementById("how-it-works")
                    ?.scrollIntoView({ behavior: "smooth" });
                }}
              >
                How it works
              </Button>
            </div>

            <p className="mt-6 text-sm text-muted-foreground">
              Disclaimer: This is for general fitness guidance only and does not provide
              medical advice. Consult a clinician if you have concerns.
            </p>
          </div>

          {/* Feature cards */}
          <div className="grid gap-4">
            <Card>
              <CardHeader>
                <CardTitle>Safety-first filtering</CardTitle>
              </CardHeader>
              <CardContent className="text-muted-foreground">
                Rule-based constraints remove exercises that may be unsuitable
                for knee, back, or shoulder limitations and high-impact needs.
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Explainable recommendations</CardTitle>
              </CardHeader>
              <CardContent className="text-muted-foreground">
                Every exercise includes short “reasons” to help users understand
                why it matches their profile.
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Warm-up • Main • Cool-down</CardTitle>
              </CardHeader>
              <CardContent className="text-muted-foreground">
                Recommendations are grouped into phases to produce a realistic,
                structured workout plan.
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* How it works section */}
      <section id="how-it-works" className="mx-auto max-w-6xl px-6 pb-16">
        <Card>
          <CardHeader>
            <CardTitle>How the system works</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-sm text-muted-foreground">
            <p>
              The system combines rule-based safety filtering with machine-learning
              suitability scoring to recommend exercises aligned with user health
              constraints and goals.
            </p>
            <p>
              Safety constraints remove exercises incompatible with injuries, BMI,
              or equipment availability before the machine-learning model ranks
              suitable options.
            </p>
            <p>
              Recommendations are grouped into warm-up, main, and cool-down phases,
              with explanations provided to support transparency and user trust.
            </p>
          </CardContent>
        </Card>
      </section>
    </main>
  );
}