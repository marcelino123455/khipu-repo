# Compila las slides y el informe con XeLaTeX (latexmk). Desde la raíz del repo:
#   make -C entrega todo        # slides + informe
#   make -C entrega slides      # entrega/slides/slides.pdf
#   make -C entrega informe     # entrega/informe/informe.pdf
#   make -C entrega limpiar     # borra los auxiliares y conserva los PDF
LATEXMK = latexmk -xelatex -interaction=nonstopmode -halt-on-error

.PHONY: slides informe todo limpiar

slides:
	cd slides && $(LATEXMK) slides.tex

informe:
	cd informe && $(LATEXMK) informe.tex

todo: slides informe

limpiar:
	cd slides && latexmk -c slides.tex
	cd informe && latexmk -c informe.tex
	rm -f slides/*.nav slides/*.snm slides/*.xdv informe/*.xdv
