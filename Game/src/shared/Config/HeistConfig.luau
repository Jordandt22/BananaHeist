--!strict
return table.freeze({
	StartSeconds = 5, -- everyone stays ready this long, then the heist starts
	EscapeSeconds = 5, -- everyone waits in the van this long, then it drives off
	RestartSeconds = 6, -- from the end of a heist until the crew gathers for the next
})
