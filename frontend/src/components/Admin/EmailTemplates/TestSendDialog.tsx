import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation } from "@tanstack/react-query"
import { Mail } from "lucide-react"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import type { EmailTemplatePublic } from "@/client"
import { TemplatesService } from "@/client"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { DropdownMenuItem } from "@/components/ui/dropdown-menu"
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
  FormDescription,
} from "@/components/ui/form"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import useCustomToast from "@/hooks/useCustomToast"

const formSchema = z.object({
  recipient_email: z.string().email("Invalid email address"),
  context: z.string().min(2, "Context must be valid JSON"),
})

type FormData = z.infer<typeof formSchema>

interface TestSendDialogProps {
  template: EmailTemplatePublic
  onSuccess: () => void
}

const TestSendDialog = ({ template, onSuccess }: TestSendDialogProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const { showSuccessToast, showErrorToast } = useCustomToast()

  // Generate example context based on required variables
  const exampleContext =
    template.required_variables?.reduce(
      (acc, variable) => {
        acc[variable] = `example_${variable}`
        return acc
      },
      {} as Record<string, string>
    ) || {}

  const form = useForm<FormData>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      recipient_email: "",
      context: JSON.stringify(exampleContext, null, 2),
    },
  })

  const mutation = useMutation({
    mutationFn: (data: FormData) => {
      let contextObj
      try {
        contextObj = JSON.parse(data.context)
      } catch (e) {
        throw new Error("Invalid JSON in context field")
      }

      return TemplatesService.testSendTemplate({
        requestBody: {
          template_id: template.id,
          recipient_email: data.recipient_email,
          context: contextObj,
        },
      })
    },
    onSuccess: () => {
      showSuccessToast("Test email sent successfully")
      form.reset()
      setIsOpen(false)
      onSuccess()
    },
    onError: (error: any) => {
      showErrorToast(
        `Failed to send test email: ${error.body?.detail || "Unknown error"}`
      )
    },
  })

  const onSubmit = (data: FormData) => {
    mutation.mutate(data)
  }

  return (
    <>
      <DropdownMenuItem
        onSelect={(e) => e.preventDefault()}
        onClick={() => setIsOpen(true)}
      >
        <Mail />
        Test Send
      </DropdownMenuItem>

      <Dialog open={isOpen} onOpenChange={setIsOpen}>
        <DialogContent className="sm:max-w-md">
          <DialogHeader>
            <DialogTitle>Send Test Email</DialogTitle>
            <DialogDescription>
              Send a test email using the "{template.name}" template
            </DialogDescription>
          </DialogHeader>
          <Form {...form}>
            <form onSubmit={form.handleSubmit(onSubmit)}>
              <div className="grid gap-4 py-4">
                <FormField
                  control={form.control}
                  name="recipient_email"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>
                        Recipient Email{" "}
                        <span className="text-destructive">*</span>
                      </FormLabel>
                      <FormControl>
                        <Input
                          placeholder="test@example.com"
                          type="email"
                          {...field}
                        />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />

                <FormField
                  control={form.control}
                  name="context"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>
                        Context Variables (JSON){" "}
                        <span className="text-destructive">*</span>
                      </FormLabel>
                      <FormControl>
                        <Textarea
                          placeholder='{"variable": "value"}'
                          className="font-mono text-sm"
                          rows={8}
                          {...field}
                        />
                      </FormControl>
                      {template.required_variables &&
                        template.required_variables.length > 0 && (
                          <FormDescription>
                            Required: {template.required_variables.join(", ")}
                          </FormDescription>
                        )}
                      <FormMessage />
                    </FormItem>
                  )}
                />
              </div>

              <DialogFooter>
                <DialogClose asChild>
                  <Button variant="outline" disabled={mutation.isPending}>
                    Cancel
                  </Button>
                </DialogClose>
                <Button type="submit" disabled={mutation.isPending}>
                  {mutation.isPending ? "Sending..." : "Send Test"}
                </Button>
              </DialogFooter>
            </form>
          </Form>
        </DialogContent>
      </Dialog>
    </>
  )
}

export default TestSendDialog
