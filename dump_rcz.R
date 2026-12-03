# dump_rcz.R - write the R objects step 0.8.1 needs to plain little-endian binary files.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name (MV2, Munim, Inc.).
#
# Usage: Rscript dump_rcz.R <folder with the authors' .rds files> <output folder>
# Data: Raghuram & Coffel, doi:10.5281/zenodo.20185245 (CC BY 4.0).
# Writes <name>.bin (doubles in R's column-major order) and manifest.tsv with one line per
# object: name, status, kind, dims, extent (xmin,xmax,ymin,ymax or NA), file.
# Prints no data values. Uses the raster package if it is installed; otherwise it reads the
# S4 slots of in-memory Raster objects directly.

args <- commandArgs(trailingOnly = TRUE)
src <- args[1]
dst <- args[2]
dir.create(dst, showWarnings = FALSE, recursive = TRUE)
have_raster <- suppressWarnings(suppressMessages(requireNamespace("raster", quietly = TRUE)))
if (have_raster) suppressWarnings(suppressMessages(library(raster)))
cat(R.version.string, "| raster package:", have_raster, "\n")

arrays <- c(ystd = "standardized_detrended_yield_corn_45km_1960_2019_array.rds",
            kdd = "detrended_corn_gs_kdd_45km_1960_2019.rds",
            gdd = "detrended_corn_gs_gdd_45km_1960_2019.rds",
            yraw = "yield_stack_kgpha_45km_1960_2019.rds",
            pimask = "production_irrigation_mask_45km.rds")
frames <- c(natwin = "national_window_sensitivity_df_45km.rds")

fmt_ext <- function(e) paste(sprintf("%.17g", e), collapse = ",")

to_arr <- function(o) {
  if (!isS4(o) && (is.numeric(o) || is.logical(o)) && !is.null(dim(o))) {
    d <- dim(o)
    if (length(d) == 2) d <- c(d, 1L)
    return(list(arr = array(as.double(o), d), ext = NULL, kind = "array"))
  }
  if (isS4(o)) {
    cls <- class(o)[1]
    if (have_raster && methods::is(o, "Raster")) {
      a <- as.array(o)
      e <- raster::extent(o)
      return(list(arr = array(as.double(a), dim(a)),
                  ext = c(e@xmin, e@xmax, e@ymin, e@ymax), kind = cls))
    }
    nr <- attr(o, "nrows", exact = TRUE)
    nc <- attr(o, "ncols", exact = TRUE)
    e <- attr(o, "extent", exact = TRUE)
    ext <- c(attr(e, "xmin"), attr(e, "xmax"), attr(e, "ymin"), attr(e, "ymax"))
    d <- attr(o, "data", exact = TRUE)
    v <- attr(d, "values", exact = TRUE)
    if (is.null(v) || length(v) == 0) stop(paste("no in-memory values in", cls))
    v <- as.matrix(v)
    nl <- ncol(v)
    a <- array(NA_real_, c(nr, nc, nl))
    for (l in seq_len(nl)) a[, , l] <- matrix(as.double(v[, l]), nrow = nr, ncol = nc, byrow = TRUE)
    return(list(arr = a, ext = ext, kind = paste0(cls, "-slots")))
  }
  stop(paste("unsupported object of class", paste(class(o), collapse = "/")))
}

man <- file(file.path(dst, "manifest.tsv"), "w")
for (nm in names(arrays)) {
  f <- file.path(src, arrays[[nm]])
  line <- tryCatch({
    r <- to_arr(readRDS(f))
    out <- file.path(dst, paste0(nm, ".bin"))
    con <- file(out, "wb")
    writeBin(as.double(r$arr), con, size = 8, endian = "little")
    close(con)
    ext <- if (is.null(r$ext)) "NA" else fmt_ext(r$ext)
    paste(nm, "ok", r$kind, paste(dim(r$arr), collapse = ","), ext, basename(out), sep = "\t")
  }, error = function(e) {
    paste(nm, "error", gsub("[\t\r\n]", " ", conditionMessage(e)), "NA", "NA", "NA", sep = "\t")
  })
  writeLines(line, man)
  cat(line, "\n")
}
for (nm in names(frames)) {
  f <- file.path(src, frames[[nm]])
  line <- tryCatch({
    o <- as.data.frame(readRDS(f))
    out <- file.path(dst, paste0(nm, ".csv"))
    write.csv(o, out, row.names = FALSE)
    paste(nm, "ok", "data.frame", paste(dim(o), collapse = ","), "NA", basename(out), sep = "\t")
  }, error = function(e) {
    paste(nm, "error", gsub("[\t\r\n]", " ", conditionMessage(e)), "NA", "NA", "NA", sep = "\t")
  })
  writeLines(line, man)
  cat(line, "\n")
}
close(man)
