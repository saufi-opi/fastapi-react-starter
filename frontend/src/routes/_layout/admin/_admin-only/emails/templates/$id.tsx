import {
  useSuspenseQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query"
import { createFileRoute, useNavigate } from "@tanstack/react-router"
import { useRef, useState, useEffect } from "react"
import EmailEditor, { EditorRef } from "react-email-editor"

import { TemplatesService } from "@/client"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import useCustomToast from "@/hooks/useCustomToast"
import { useTheme } from "next-themes"

export const Route = createFileRoute("/_layout/admin/_admin-only/emails/templates/$id")(
  {
    component: EmailTemplateEditor,
  }
)

function EmailTemplateEditor() {
  const { id } = Route.useParams()
  const navigate = useNavigate()
  const { theme } = useTheme()
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()

  const emailEditorRef = useRef<EditorRef>(null)
  const [name, setName] = useState("")
  const [slug, setSlug] = useState("")
  const [subject, setSubject] = useState("")
  const [description, setDescription] = useState("")

  // Load template
  const { data: template } = useSuspenseQuery({
    queryKey: ["email-template", id],
    queryFn: () => TemplatesService.readTemplate({ templateId: id }),
  })

  // Initialize form fields when template loads
  useEffect(() => {
    if (template) {
      setName(template.name)
      setSlug(template.slug)
      setSubject(template.subject)
      setDescription(template.description || "")
    }
  }, [template])

  // Save mutation
  const saveMutation = useMutation({
    mutationFn: async () => {
      return new Promise((resolve, reject) => {
        const editor = emailEditorRef.current?.editor
        if (!editor) {
          reject(new Error("Editor not ready"))
          return
        }

        editor.exportHtml((data: { design: any; html: string }) => {
          const { design, html } = data

          TemplatesService.updateTemplate({
            templateId: id,
            requestBody: {
              name,
              slug,
              subject,
              description,
              json_content: JSON.stringify(design),
              html_content: html,
            },
          })
            .then(resolve)
            .catch(reject)
        })
      })
    },
    onSuccess: () => {
      showSuccessToast("Template saved successfully")
      queryClient.invalidateQueries({ queryKey: ["email-templates"] })
      queryClient.invalidateQueries({ queryKey: ["email-template", id] })
    },
    onError: (error: any) => {
      showErrorToast(
        `Failed to save template: ${error.message || "Unknown error"}`
      )
    },
  })

  const onReady = (unlayer: any) => {
    // Load design into editor
    if (template.json_content) {
      try {
        const design = JSON.parse(template.json_content)
        unlayer.loadDesign(design)
      } catch (e) {
        console.error("Failed to load design:", e)
      }
    }
  }

  return (
    <div className="flex flex-col h-screen">
      {/* Header */}
      <div className="border-b bg-background p-4">
        <div className="flex items-center justify-between max-w-7xl mx-auto gap-4">
          <div className="flex-1 grid grid-cols-2 gap-4">
            <div>
              <Label htmlFor="name">Template Name</Label>
              <Input
                id="name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Template name"
              />
            </div>
            <div>
              <Label htmlFor="slug">Slug</Label>
              <Input
                id="slug"
                value={slug}
                onChange={(e) => setSlug(e.target.value)}
                placeholder="template_slug"
              />
            </div>
            <div className="col-span-2">
              <Label htmlFor="subject">Subject Line</Label>
              <Input
                id="subject"
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                placeholder="Email subject with {{ variables }}"
              />
            </div>
            <div className="col-span-2">
              <Label htmlFor="description">Description (Optional)</Label>
              <Textarea
                id="description"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Template description"
                rows={2}
              />
            </div>
          </div>

          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={() => navigate({ to: "/admin/emails/templates" })}
            >
              Cancel
            </Button>
            <Button
              onClick={() => saveMutation.mutate()}
              disabled={saveMutation.isPending}
            >
              {saveMutation.isPending ? "Saving..." : "Save Template"}
            </Button>
          </div>
        </div>
      </div>

      {/* Editor */}
      <div className="flex-1">
        <EmailEditor
          ref={emailEditorRef}
          onReady={onReady}
          options={{
            appearance: {
              theme: theme === "dark" ? "dark" : "light",
            },
          }}
        />
      </div>
    </div>
  )
}
