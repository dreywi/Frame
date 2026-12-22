class DataMixin:
    title_page = ""

    def get_mixin_context(self, **kwargs):
        context = kwargs
        context["title"] = self.title_page
        return context

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.get_mixin_context())
        return context
