package com.scopemail

interface Platform {
    val name: String
}

expect fun getPlatform(): Platform