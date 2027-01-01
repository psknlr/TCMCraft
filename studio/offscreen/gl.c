/* A WebGL2-like context for looking at pictures without a browser: Mesa's own OpenGL, called through one door.
 * The x86-64 calling convention keeps whole numbers and floats in separate registers, so one prototype serves every call. */
#include <node_api.h>
#include <dlfcn.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
typedef void *P;
static P (*getproc)(const char *);
#define ARGC 16
static napi_value init(napi_env e, napi_callback_info i) {
  void *x = dlopen("libX11.so.6", RTLD_NOW | RTLD_GLOBAL), *g = dlopen("libGL.so.1", RTLD_NOW | RTLD_GLOBAL);
  if (!x || !g) { napi_throw_error(e, 0, "no libGL"); return 0; }
  P (*open)(const char *) = dlsym(x, "XOpenDisplay");
  P *(*choose)(P, int, P, int *) = dlsym(g, "glXChooseFBConfig");
  unsigned long (*pbuf)(P, P, int *) = dlsym(g, "glXCreatePbuffer");
  int (*cur)(P, unsigned long, unsigned long, P) = dlsym(g, "glXMakeContextCurrent");
  getproc = dlsym(g, "glXGetProcAddress");
  P d = open(0);
  if (!d) { napi_throw_error(e, 0, "no display: run under xvfb-run"); return 0; }
  int n, a[] = {0x8010, 4, 0x8011, 1, 0};
  P *c = choose(d, 0, a, &n);
  P (*make)(P, P, P, int, int *) = getproc("glXCreateContextAttribsARB");
  int v[] = {0x2091, 4, 0x2092, 5, 0x9126, 1, 0}, s[] = {0x8041, 16, 0x8040, 16, 0};
  P ctx = make(d, c[0], 0, 1, v);
  unsigned long b = pbuf(d, c[0], s);
  if (!cur(d, b, b, ctx)) napi_throw_error(e, 0, "no context");
  return 0;
}
static napi_value proc(napi_env e, napi_callback_info i) {
  size_t n = 1; napi_value a[1]; char s[128]; size_t l; napi_get_cb_info(e, i, &n, a, 0, 0);
  napi_get_value_string_utf8(e, a[0], s, 128, &l);
  napi_value r; napi_create_double(e, (double)(long)getproc(s), &r); return r;
}
/* call(fn, sig, ...): i whole number, f float, p buffer/offset/null, s string */
static napi_value call(napi_env e, napi_callback_info info) {
  size_t n = ARGC; napi_value a[ARGC]; napi_get_cb_info(e, info, &n, a, 0, 0);
  double fn; char sig[32]; size_t l; napi_get_value_double(e, a[0], &fn); napi_get_value_string_utf8(e, a[1], sig, 32, &l);
  long w[12] = {0}; float f[8] = {0}; int nw = 0, nf = 0; char *held[4]; int nh = 0;
  for (size_t k = 0; k < l && k + 2 < n; k++) {
    napi_value v = a[k + 2]; double x = 0; napi_valuetype t; napi_typeof(e, v, &t);
    if (sig[k] == 'f') { napi_get_value_double(e, v, &x); f[nf++] = (float)x; }
    else if (sig[k] == 'i') { if (t == napi_boolean) { bool b; napi_get_value_bool(e, v, &b); x = b; } else if (t == napi_number) napi_get_value_double(e, v, &x); w[nw++] = (long)x; }
    else if (sig[k] == 's') { size_t m; napi_get_value_string_utf8(e, v, 0, 0, &m); char *s = malloc(m + 1); napi_get_value_string_utf8(e, v, s, m + 1, &m); held[nh++] = s; w[nw++] = (long)s; }
    else { if (t == napi_object) { bool ta; napi_is_typedarray(e, v, &ta); void *d = 0; if (ta) { size_t len, off; napi_typedarray_type ty; napi_value ab; napi_get_typedarray_info(e, v, &ty, &len, &d, &ab, &off); } else { size_t len; napi_get_arraybuffer_info(e, v, &d, &len); } w[nw++] = (long)d; }
      else { if (t == napi_number) napi_get_value_double(e, v, &x); w[nw++] = (long)x; } }
  }
  long (*g)(long, long, long, long, long, long, float, float, float, float, float, float, float, float, long, long, long, long, long, long) = (void *)(long)fn;
  long r = g(w[0], w[1], w[2], w[3], w[4], w[5], f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7], w[6], w[7], w[8], w[9], w[10], w[11]);
  while (nh) free(held[--nh]);
  napi_value out; napi_create_double(e, (double)(int)r, &out); return out;
}
static napi_value source(napi_env e, napi_callback_info info) {
  size_t n = 3; napi_value a[3]; napi_get_cb_info(e, info, &n, a, 0, 0); double fn, sh; size_t m;
  napi_get_value_double(e, a[0], &fn); napi_get_value_double(e, a[1], &sh); napi_get_value_string_utf8(e, a[2], 0, 0, &m);
  char *s = malloc(m + 1); napi_get_value_string_utf8(e, a[2], s, m + 1, &m); const char *q = s;
  ((void (*)(unsigned, int, const char **, int *))(long)fn)((unsigned)sh, 1, &q, 0); free(s); return 0;
}
NAPI_MODULE_INIT() {
  napi_value f;
#define F(x) napi_create_function(env, #x, NAPI_AUTO_LENGTH, x, 0, &f); napi_set_named_property(env, exports, #x, f);
  F(init) F(proc) F(call) F(source)
  return exports;
}
