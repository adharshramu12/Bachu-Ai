"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useCreateOrganization } from "@/hooks/use-organizations";

const schema = z.object({
  name: z.string().min(1, "Name is required").max(200),
  slug: z.string().max(80).optional(),
});

type Values = z.infer<typeof schema>;

export function CreateOrganizationForm() {
  const create = useCreateOrganization();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: { name: "", slug: "" },
  });

  const onSubmit = handleSubmit(async (values) => {
    await create.mutateAsync({ name: values.name, slug: values.slug || undefined });
    reset();
  });

  return (
    <form onSubmit={onSubmit} className="space-y-2">
      <div className="flex flex-col gap-2 sm:flex-row">
        <Input
          placeholder="New organization name"
          aria-label="Organization name"
          aria-invalid={Boolean(errors.name)}
          {...register("name")}
        />
        <Button type="submit" disabled={isSubmitting || create.isPending}>
          {create.isPending ? "Creating…" : "Create"}
        </Button>
      </div>
      {errors.name ? <p className="text-xs text-red-400">{errors.name.message}</p> : null}
      {create.isError ? (
        <p className="text-xs text-red-400">{(create.error as Error).message}</p>
      ) : null}
    </form>
  );
}
