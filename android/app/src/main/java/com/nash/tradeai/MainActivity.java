package com.nash.tradeai;
import android.app.Activity;
import android.os.Bundle;
import android.webkit.*;
import android.net.Uri;
public class MainActivity extends Activity {
 @Override public void onCreate(Bundle state){super.onCreate(state); WebView w=new WebView(this);setContentView(w);w.getSettings().setJavaScriptEnabled(true);w.getSettings().setAllowFileAccess(false);w.getSettings().setAllowContentAccess(false);w.setWebViewClient(new WebViewClient(){
 @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){Uri u=r.getUrl();if("https".equals(u.getScheme())&&"appassets.androidplatform.net".equals(u.getHost())){String p=u.getPath();if(p!=null&&p.matches("/(index.html|app.js|icon.svg|manifest.json|sw.js)"))try{return new WebResourceResponse(p.endsWith(".js")?"application/javascript":p.endsWith(".svg")?"image/svg+xml":p.endsWith(".json")?"application/json":"text/html","UTF-8",getAssets().open(p.substring(1)));}catch(Exception ignored){} }return super.shouldInterceptRequest(v,r);}
 @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return true;}
 });w.loadUrl("https://appassets.androidplatform.net/index.html");}
}