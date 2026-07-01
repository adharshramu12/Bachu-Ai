"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";

import { Logo } from "@bachu/ui";

import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

export function Hero() {
  return (
    <section className="relative mx-auto flex max-w-3xl flex-col items-center px-6 pt-28 pb-20 text-center">
      <motion.div
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
      >
        <Badge variant="outline" className="mb-6 gap-2">
          <Logo className="h-3.5 w-3.5 text-primary" />
          The First Living Organization Platform
        </Badge>
      </motion.div>

      <motion.h1
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.55, delay: 0.05, ease: "easeOut" }}
        className="text-balance text-4xl font-semibold tracking-tight sm:text-5xl"
      >
        Build organizations, not chatbots.
      </motion.h1>

      <motion.p
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.55, delay: 0.12, ease: "easeOut" }}
        className="mt-5 max-w-xl text-pretty text-base text-muted-foreground sm:text-lg"
      >
        BACHU lets you create intelligent organizations that plan, collaborate, debate, decide, and
        remember — running live on your model of choice, local or cloud.
      </motion.p>

      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.55, delay: 0.18, ease: "easeOut" }}
        className="mt-9 flex items-center gap-3"
      >
        <Button asChild size="lg">
          <Link href="/dashboard">
            Open the app
            <ArrowRight />
          </Link>
        </Button>
        <Button asChild variant="outline" size="lg">
          <a href="https://github.com" target="_blank" rel="noreferrer">
            Documentation
          </a>
        </Button>
      </motion.div>
    </section>
  );
}
