all:
	# -shell escape : nécessaire pour minted
	pdflatex -shell-escape rapport-Bentrah-Yin.tex
	# on compile une deuxième fois pour les références
	pdflatex -shell-escape rapport-Bentrah-Yin.tex


	

clean:
	rm -rf *bak *~ *out *log *aux _minted-report *.aex
